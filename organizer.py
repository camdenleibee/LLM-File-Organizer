
from pathlib import Path
import re
import logging
from ollama import chat

# My functions that extracts text from different documents
from file_readers import ExcerptError, READERS, read_excerpt

# Helper functions
from routing import build_course_lookup, find_course_codes
from try_move import move_one


# Function that specifies rule for excel or spreadsheet files
def rule(child, plan):
   destination = f"Spreadsheets/{child.name}"
   plan.append({
      "filename": child.name,
      "category": "Spreadsheets",
      "destination": destination,
      })

# Function that uses ollama to determine the plan for the given file
def determine(child, plan, excerpt, course_folder= None, course_code=None):

   # Available folder descriptions for Ollama
   descriptions = {
    "Lectures": "Lecture slides, lecture notes, and transcripts.",
    "HW": "Homework prompts, problem sets, and homework solutions.",
    "Projects": "Project briefs, specifications, and reports.",
   }
   # Build the dictionary 
   available = {
      label: description
      for label, description in descriptions.items()
      if (course_folder / label).is_dir()
   }
   rules = "\n".join(f"{label} = {description}" for label, description in available.items())
   labels = ", ".join([*available, "Review"])

   prompt = (
    f"The course is ECE {course_code}. Classify the document type.\n"
    f"{rules}\n"
    "Review = the document type is unclear or has no available folder.\n"
    f"Choose exactly one label from: {labels}.\n"
    "Write the label, then |, then one sentence based on the excerpt.\n"
    f"Filename: {child.name}\n"
    f"Excerpt: {excerpt}\n"
   )
      
   # Get the result from ollama
   response = chat(
      model= "qwen3.5:4b-q4_K_M",
      messages= [{"role": "user", "content": prompt}],
      think= False,
      )

   # Get the category and summary from ollama's response
   reply = response.message.content.strip()
   category, separator, summary = reply.partition("|")

   category = category.removeprefix("- ").strip()
   summary = summary.strip()

   #Use for general and testing
   if course_folder is None:
      if not separator or category not in {"School", "Receipts", "Review"}:
        category = "Review"
      destination = f"{category}/{child.name}"

   # Sort ECE 309 material
   else:
    destination = "Review (Leave in place)"
    is_caption_export = (
        child.suffix.lower() == ".txt"
        and "_captions_" in child.name.lower()
    )

    if is_caption_export:
        category = "Lectures"
    elif not separator or category not in {"Lectures", "HW", "Projects"}:
        category = "Review"

    if category in {"Lectures", "HW", "Projects"} and (course_folder / category).is_dir():
        destination = str(course_folder / category / child.name)
    else:
        category = "Review"
   # Ollama reports request duration in nanoseconds. Store seconds for the preview.
   duration_ns = response.total_duration
   ollama_seconds = None
   if duration_ns is not None:
      ollama_seconds = duration_ns / 1_000_000_000

   # Add the details to the plan
   plan.append({
         "filename": child.name,
         "source": str(child.resolve()),
         "category": category,
         "destination": destination,
         "summary": summary,
         "ollama_seconds": ollama_seconds,
         })




def add_review(child, plan, reason):
   plan.append({
      "filename": child.name,
      "category": "Review",
      "destination": "Review (Leave in place)",
      "summary": reason,
   })


def main():

   #Silence PDF warnings
   logging.getLogger("pypdf._reader").addFilter(
    lambda record: not record.getMessage().startswith("Ignoring wrong pointing object")
   )


   folder_to_sort = Path('sample-files') # Retrieve path for the folder I want to look into
   print("Dry run: proposed destinations\n")
   plan = [] # List of proposed file moves

   # Get the path of Base Directory (Fall 2026)
   term_folder = (
    Path.home() / "OneDrive" / "Documents" / "College"
    / "NCSU" / "Fall-2026"
   )

   course_lookup = build_course_lookup(term_folder)

   for code, folder in sorted(course_lookup.items()):
      print(code, "->", folder.name)

   
   for child in folder_to_sort.iterdir():    # Loops and prints the names of my files inside
    if not child.is_file():
       continue
    # use specified format to dictate where the file goes
    if child.suffix.lower() in {".csv", ".xlsx"}:
       rule(child, plan)

    elif child.suffix.lower() in READERS:
       try:
          excerpt = read_excerpt(child)

       # If reading the file throws an error put the file in review folder
       except ExcerptError as error:
          add_review(child, plan, str(error))
          continue

       # No text
       if not excerpt:
          add_review(child, plan, "No readable text found.")
          continue
       
       course_codes = find_course_codes(f"{child.name} {excerpt}")

       # If the course code does not return a specified value continue 
       if len(course_codes) !=1:
          add_review(child, plan, "Could not identify exactly one course")
          continue
       course_code = next(iter(course_codes))         # Get the course number
       course_folder = course_lookup.get(course_code) # Use the course number to get the folder path

       if course_folder is None:
          add_review(child, plan, f"No folder found for ECE {course_code}.")
          continue
       
       # Use Determine function with ollama to decide where the file should be moved to 
       determine(child, plan, excerpt, course_folder=course_folder, course_code=course_code)
   
       # Dec

   # If the file is not one of the previously specified formats, place it in a review folder for further review.
    else:
       plan.append({
          "filename": child.name,
          "category": "Review",
          "destination": f"Review/{child.name}",
          })

   # Give each file its own block so long paths and summaries are easier to read.
   for number, entry in enumerate(plan, start=1):
      print(f"{number}. {entry['filename']} [{entry['category']}]")
      print(f"  Destination: {entry['destination']}")

      summary = entry.get("summary")
      if summary:
         print(f"  Summary:     {summary}")

      # Rule-based entries skip Ollama, so they have no timing to display.
      seconds = entry.get("ollama_seconds")
      if seconds is not None:
         print(f"  Ollama time: {seconds:.2f} s")
      print()

   # Ask user which file they want to move
   choice = input("Enter a file number to move, or press Enter to stop: ").strip()

   if choice.isdecimal() and 1 <= int(choice) <= len(plan):
      entry = plan[int(choice) - 1]

      if entry["category"] == "Review" or not entry.get("source"):
         print("This entry has no approved move available.")
      else:
         move_one(entry)


if __name__ == "__main__":
    main()