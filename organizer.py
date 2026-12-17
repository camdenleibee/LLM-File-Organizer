
from pathlib import Path
import re
import logging
from ollama import chat

# My file of functions that extracts text from different documents
from file_readers import ExcerptError, READERS, read_excerpt


# Function that specifies rule for excel or spreadsheet files
def rule(child, plan):
   destination = f"Spreadsheets/{child.name}"
   plan.append({
      "filename": child.name,
      "category": "Spreadsheets",
      "destination": destination,
      })

# Function that uses ollama to determine the plan for the given file
def determine(child, plan, excerpt, course_folder= None):
   if course_folder is not None:
      course_codes = set(re.findall(
         r"\bECE[\s_-]*(\d{3})\b",
         f"{child.name} {excerpt}",
         flags=re.IGNORECASE,
      ))
      if course_codes != {"309"}:
         codes = ", ".join(sorted(course_codes)) or "none"
         add_review(child, plan, f"ECE 309 could not be confirmed. Course codes found: {codes}.")
         return

   prompt = (
   "Classify the file using its filename and excerpt. Use the specified names below for classification\n"
   "School = course materials, lecture transcripts, assignments, or exam notes.\n"
   "Receipts = proof of purchase or payment, such as an order confirmation.\n"
   "Review = neither category fits, or the evidence is too limited.\n"
   "Return one line in this format: - Category | one-sentence summary.\n"
   "Base the summary only on the excerpt.\n"
   f"Filename: {child.name}\n"
   f"Excerpt: {excerpt}\n"
   )

   if course_folder is not None:
      prompt = (
         "Use the filename and excerpt to classify this document for ECE 309 (NC State Course).\n"
         "Lectures = ECE 309 lecture slides, lecture notes, or transcripts.\n"
         "HW = ECE 309 homework or assignment materials.\n"
         "Review = another course, another document type, or unclear course or type.\n"
         "Return one line: Category | one-sentence summary.\n"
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
    elif not separator or category not in {"Lectures", "HW"}:
        category = "Review"

    if category in {"Lectures", "HW"} and (course_folder / category).is_dir():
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

   # Get the path of my ECE-309 folder
   course_folder = (
    Path.home() / "OneDrive" / "Documents" / "College" / "NCSU"
    / "Fall-2026" / "ECE-309"
)
   if not course_folder.is_dir():
      raise FileNotFoundError(f"Course folder not found: {course_folder}")

   for child in folder_to_sort.iterdir():    # Loops and prints the names of my files inside
    if not child.is_file():
       continue
    # use specified format to dictate where the file goes
    if child.suffix.lower() in {".csv", ".xlsx"}:
       rule(child, plan)

    elif child.suffix.lower() in READERS:
       try:
          excerpt = read_excerpt(child)
       except ExcerptError as error:
          add_review(child, plan, str(error))
          continue
       if not excerpt:
          add_review(child, plan, "No readable text found.")
          continue
       determine(child, plan, excerpt, course_folder=course_folder)

   # If the file is not one of the previously specified formats, place it in a review folder for further review.
    else:
       plan.append({
          "filename": child.name,
          "category": "Review",
          "destination": f"Review/{child.name}",
          })

   # Give each file its own block so long paths and summaries are easier to read.
   for entry in plan:
      print(f"{entry['filename']} [{entry['category']}]")
      print(f"  Destination: {entry['destination']}")

      summary = entry.get("summary")
      if summary:
         print(f"  Summary:     {summary}")

      # Rule-based entries skip Ollama, so they have no timing to display.
      seconds = entry.get("ollama_seconds")
      if seconds is not None:
         print(f"  Ollama time: {seconds:.2f} s")
      print()



if __name__ == "__main__":
    main()