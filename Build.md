# How the organizer works

This is my walkthrough of the current build. It previews where files in `sample-files/` would go. For course documents, the preview currently targets the existing `Fall-2026/ECE-309` folder on OneDrive. The files stay in place.

## Run it

Open a terminal in the project folder with `.venv` active and Ollama running. The script uses `qwen3.5:4b-q4_K_M`.

```powershell
python organizer.py
```

`sample-files` is a relative path, so Python looks for it in the terminal's current working directory. The ECE 309 path starts from `Path.home()` and points to the course folder itself, which contains `Lectures` and `HW`.

## Where to look in the code

| Piece | What it does |
| --- | --- |
| `main()` in [organizer.py](organizer.py) | Checks the course folder, scans the sample folder, collects plan entries, and prints the preview. |
| `rule()` in [organizer.py](organizer.py) | Proposes `Spreadsheets/<filename>` for `.csv` and `.xlsx` files. |
| `read_excerpt()` in [file_readers.py](file_readers.py) | Uses the lowercase extension to look up a reader in `READERS` and calls it with the file path. |
| `determine()` in [organizer.py](organizer.py) | Checks the course evidence, asks Ollama for a category and summary, and validates the proposed destination. |
| `add_review()` in [organizer.py](organizer.py) | Adds a Review entry with a short explanation. |

## Follow one file through the script

1. **Find the file.** `main()` creates an empty `plan` list and loops over the items directly inside `sample-files/`. It skips directories and handles spreadsheets with their own rule.
2. **Read the excerpt.** For supported extensions, `READERS[suffix]` retrieves a function and `reader(path)` runs it. TXT uses Python's text reader, PDF uses `pypdf`, and DOCX uses `python-docx` to read paragraphs. Legacy DOC uses Microsoft Word through `pywin32` in read-only mode with macros disabled. The readers aim to return up to 600 characters. If a supported file raises a reader error or gives an empty excerpt, `main()` adds a Review entry and continues. An unsupported extension, such as MP4, gets a basic Review entry.
3. **Check the course.** `determine()` searches the filename and excerpt for course codes like `ECE309`, `ECE 309`, and `ECE-309`. Putting the matches in a set removes repeats. In this run, the file goes to Ollama only if the resulting set is exactly `{"309"}`. For example, `HW 5 (1).pdf` shows ECE 303 in its excerpt, so Python holds it for Review.
4. **Choose a destination.** Ollama receives the filename and excerpt and is asked for `Category | one-sentence summary`. Python splits the reply at the first pipe. A recognized TXT caption export uses the `Lectures` category from its filename. Other documents use a valid `Lectures` or `HW` label from the reply. Python checks that the selected subfolder exists before proposing its full path. Anything that fails these checks stays in Review.
5. **Print the plan.** Each entry is a dictionary with a filename, category, and destination. It may also contain a summary or Ollama time. The preview uses `Summary` for both model descriptions and reasons for Review. Ollama's request duration is converted from nanoseconds to seconds and shown when available.

## What to know about this build

- The saved code only routes course documents into ECE 309 in Fall 2026. The more general `School` and `Receipts` prompt in `determine()` applies when a caller leaves out the course folder. `main()` currently passes the course folder on every model-backed route.
- The PDF reader's `return` is currently inside its page loop. It usually returns after the first page. If the loop hits `break` before reaching that line, the function can return `None`, which the organizer treats as an empty excerpt.
- The model can return an unexpected label or format. The preview shows the result of Python's checks, so a summary can sound right while the entry still lands in Review.
- The warning filter hides the repeated `Ignoring wrong pointing object` message from the PDF reader. Other warnings can still appear.

