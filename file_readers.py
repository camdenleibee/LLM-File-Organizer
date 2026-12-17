# File that extracts text from .doc, .docx, and .pdf files to give to 
from pypdf import PdfReader
from docx import Document
from win32com.client import DispatchEx

from zipfile import BadZipFile
from docx.opc.exceptions import PackageNotFoundError
from pypdf.errors import PdfReadError
from pywintypes import com_error

# Function for .txt extension
def text_excerpt(path):
    with path.open(encoding="utf-8-sig") as file:
        return file.read(600).strip()

# Function that takes a pdf and turns it into text
def pdf_excerpt(child):
   reader = PdfReader(child)
   words = []
   target_word_count = 600

   # Loop through the pdf and extract text 
   for page in reader.pages:
      page_text = page.extract_text()
      if page_text:
         # Split the page text by whitespace into individual words
         words.extend(page_text.split())
         
         # Stop reading further pages once we have enough words
         if len(words) >= target_word_count:
               break
         
      return " ".join(words)[:600]

def docx_excerpt(path):
   document = Document(path)    # opens the file
   paragraphs = [paragraph.text for paragraph in document.paragraphs]
   return " ".join(paragraphs).strip()[:600]


# Function for extracting text from .doc
def doc_excerpt(path):
    word = DispatchEx("Word.Application")
    try:
        word.Visible = False
        word.AutomationSecurity = 3  # Disable macros.
        document = word.Documents.Open(
            str(path.resolve()),
            ReadOnly=True,
            AddToRecentFiles=False,
        )
        try:
            return " ".join(document.Content.Text.split())[:600]
        finally:
            document.Close(SaveChanges=False)
    finally:
        word.Quit(SaveChanges=False)


class ExcerptError(Exception):
    pass

# Map each extension to the function that reads that type of file.
READERS = {
    ".txt": text_excerpt,
    ".pdf": pdf_excerpt,
    ".docx": docx_excerpt,
    ".doc": doc_excerpt,
}

def read_excerpt(path):
    #Normalize the extension and call the correct reader function
    suffix = path.suffix.lower()
    reader = READERS[suffix]

    try:
        return reader(path)
    except (OSError, ValueError, BadZipFile, PackageNotFoundError,
            PdfReadError, com_error) as error:
        # Give a general error and keep the original cause in traceback for debugging
        raise ExcerptError(f"Could not read {path.name}") from error