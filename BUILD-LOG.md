# Build log

## December 10, 2026

- Set up the project in VS Code, activated the virtual environment, and verified Python 3.13.12 by running `organizer.py`.
- Initialized Git, added a rule to ignore `.venv/`, made the first commit, and drafted a short README.
- Used `pathlib` to list sample files. The script labels `.csv` and `.xlsx` files as Spreadsheets, reads UTF-8 text from `.txt` files, and prints a classification prompt with the filename and excerpt. The script leaves the sample files in place.
- Installed Ollama and tested Qwen3.5 4B in the terminal with thinking disabled. The receipt example returned Receipts in 2.09 seconds. With the excerpt removed, it returned Review in 0.26 seconds. Both runs used an already-loaded model, and Ollama reused some prompt tokens.

**What I learned:** Python resolves a relative path from its working directory. A filename can be ambiguous on its own, and a short excerpt can give the model enough evidence to classify it.

**Next session:** Install the Ollama Python client in `.venv`, send the existing prompt to the local model, and check that `scan_042.txt` prints Receipts and `notes.txt` prints Review. The Python-to-Ollama connection is pending.


## December 16, 2026

**What I learned:** LLM's can be very limited due to 
