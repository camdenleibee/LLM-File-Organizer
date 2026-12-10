
from pathlib import Path


def main():
   p = Path('sample-files') # Gets the path for the folder I want to look into
   for child in p.iterdir():    # Loops and prints the names of my files inside

    if child.suffix == ".csv" or child.suffix == ".xlsx":
       print(child.name, "Spreadsheets")

    else:
       print(child.name, "Review")
       

    
if __name__ == "__main__":
    main()