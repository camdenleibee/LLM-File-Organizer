
from pathlib import Path
from ollama import chat
from pypdf import PdfReader
# Function that specifies rule for excel or spreadsheet files
def rule(child, plan):
   plan.append({
      "filename": child.name,
      "category": "Spreadsheets",
      "destination": f"Spreadsheets/{child.name}",
      })

# Function that uses ollama to determine the plan for the given file 
def determine(child, plan, excerpt):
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

   if not separator or category not in {"School", "Receipts", "Review"}:
    category = "Review"

   # Add the details to the plan
   plan.append({
         "filename": child.name,
         "category": category,
         "destination": f"{category}/{child.name}",
         "summary": summary,
         })
   
# Function that takes a pdf and turns it into text
def my_pdf(child, plan):
   reader = PdfReader(child)
   words = []
   target_word_count = 500

   # Loop through the pdf and extract text 
   for page in reader.pages:
      page_text = page.extract_text()
      if page_text:
         # Split the page text by whitespace into individual words
         words.extend(page_text.split())
         
         # Stop reading further pages once we have enough words
         if len(words) >= target_word_count:
               break
         
      # Take the text from pdf and give it to ollama to determine where the file should live  
      excerpt = " ".join(words)[:500]
      determine(child, plan, excerpt)

def main():
   p = Path('sample-files') # Gets the path for the folder I want to look into
   print("FILES:\n")
   plan = [] # List of proposed file moves  

   for child in p.iterdir():    # Loops and prints the names of my files inside
    # use specified format to dictate where the file goes
    if child.suffix.lower() in {".csv", ".xlsx"}:
       rule(child, plan)

    # For a text or pdf file use ollama to determine what is inside and specify where the file should go
    elif child.suffix.lower() == ".txt":
      excerpt = child.read_text(encoding="utf-8")[:500]
      determine(child, plan, excerpt)

    # Get the text out of the pdf file and send that to ollama
    elif child.suffix.lower() == ".pdf":
      my_pdf(child, plan)

   # If the file is not one of the previously specified formats, place it in a review folder for further review.
    else:
       plan.append({
          "filename": child.name,
          "category": "Review",
          "destination": f"Review/{child.name}",
          })
       
   # only print the summary if one is provided
   for entry in plan:
      line = f"{entry['filename']} → {entry['destination']}"
      summary = entry.get("summary", "")
      if summary:
        line += f" | {summary}"
      print(line)

if __name__ == "__main__":
    main()