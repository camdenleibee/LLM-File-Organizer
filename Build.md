# How the organizer works

This is my walkthrough of the file organizer. The dry run previews destinations for files in `sample-files/` and leaves the files in place.

## Run it

Open a terminal in the project folder with `.venv` active and Ollama running. The script uses `qwen3.5:4b-q4_K_M`.

```powershell
python organizer.py
```

`sample-files` is a relative path, so Python looks for it in the terminal's current working directory. The lookup starts from the `Fall-2026` folder under the NCSU directory in OneDrive.

**Current checkpoint.** A temporary `return` in `main()` ends the run after it prints the course lookup. The dry-run steps below describe the code that follows that checkpoint.

## Where to look in the code

| Piece | What it does |
| --- | --- |
| `main()` in [organizer.py](organizer.py) | Builds and prints the course lookup. The rest of the function scans samples, collects plan entries, and prints the preview. |
| `build_course_lookup()` in [routing.py](routing.py) | Maps course numbers to the actual folder paths inside one semester. |
| `rule()` in [organizer.py](organizer.py) | Proposes `Spreadsheets/<filename>` for `.csv` and `.xlsx` files. |
| `read_excerpt()` in [file_readers.py](file_readers.py) | Uses the lowercase extension to look up a reader in `READERS` and calls it with the file path. |
| `determine()` in [organizer.py](organizer.py) | Checks the course evidence, asks Ollama for a category and summary, and validates the proposed destination. |
| `add_review()` in [organizer.py](organizer.py) | Adds a Review entry with a short explanation. |

## Routing variables

| Variable | What it holds | Example |
| --- | --- | --- |
| `term_folder` | A `Path` to the semester folder. This is the input to `build_course_lookup()`. | `NCSU/Fall-2026` |
| `folder` | One item in the semester folder. `folder.name` gives the name that the regex checks. | The full path ending in `ECE-309` |
| `course_lookup` | A dictionary built once per run. Each key is a course number and each value is the actual folder `Path`. | `"309"` maps to the path ending in `ECE-309` |
| `course_codes` | A set of all distinct course numbers found in a document's filename and excerpt. It can be empty or contain multiple numbers. | `{"309"}` |
| `course_code` | A single course number as a string. The folder scan takes it from `match.group(1)`. For a document, I can use it as a lookup key when the set contains exactly one number. | `"309"` |
| `course_folder` | The full `Path` for one course. This is the folder `determine()` uses to check for a destination such as `Lectures` or `HW`. | The full path ending in `Fall-2026/ECE-309` |

For example, `find_course_codes("Lecture notes for ECE 309")` gives me `{"309"}`. The one course number is `"309"`. Looking up `course_lookup.get("309")` gives me the course folder, with its real spelling on disk. The console prints only its name, `ECE-309`, for readability.

## Follow one file through the script

1. **Find the file.** `main()` creates an empty `plan` list and loops over the items directly inside `sample-files/`. It skips directories and handles spreadsheets with their own rule.
2. **Read the excerpt.** For supported extensions, `READERS[suffix]` retrieves a function and `reader(path)` runs it. TXT uses Python's text reader, PDF uses `pypdf`, and DOCX uses `python-docx` to read paragraphs. Legacy DOC uses Microsoft Word through `pywin32` in read-only mode with macros disabled. The readers aim to return up to 600 characters. If a supported file raises a reader error or gives an empty excerpt, `main()` adds a Review entry and continues. An unsupported extension, such as MP4, gets a basic Review entry.
3. **Check the course.** `determine()` searches the filename and excerpt for course codes like `ECE309`, `ECE 309`, and `ECE-309`. Putting the matches in a set removes repeats. In this run, the file goes to Ollama only if the resulting set is exactly `{"309"}`. For example, `HW 5 (1).pdf` shows ECE 303 in its excerpt, so Python holds it for Review.
4. **Choose a destination.** Ollama receives the filename and excerpt and is asked for `Category | one-sentence summary`. Python splits the reply at the first pipe. A recognized TXT caption export uses the `Lectures` category from its filename. Other documents use a valid `Lectures` or `HW` label from the reply. Python checks that the selected subfolder exists before proposing its full path. Anything that fails these checks stays in Review.
5. **Print the plan.** Each entry is a dictionary with a filename, category, and destination. It may also contain a summary or Ollama time. The preview uses `Summary` for both model descriptions and reasons for Review. Ollama's request duration is converted from nanoseconds to seconds and shown when available.

## What to know about this build

- The course lookup now finds several courses in Fall 2026. `main()` currently prints that lookup and returns. The classifier further down still uses the ECE 309 check and prompt.
- The PDF reader's `return` is currently inside its page loop. It usually returns after the first page. If the loop hits `break` before reaching that line, the function can return `None`, which the organizer treats as an empty excerpt.
- The model can return an unexpected label or format. The preview shows the result of Python's checks, so a summary can sound right while the entry still lands in Review.
- The warning filter hides the repeated `Ignoring wrong pointing object` message from the PDF reader. Other warnings can still appear.

