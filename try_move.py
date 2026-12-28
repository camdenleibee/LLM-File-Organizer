from pathlib import Path


# Function that checks the paths, shows you exactly what you’re approving,
# and moves the file only after you type MOVE
def move_one(entry):
    # Get the source and destination of specified entry
    source = Path(entry["source"])
    destination = Path(entry["destination"])

    #Throw error message if the file or destination don't exist
    if not source.is_file() or not destination.parent.is_dir():
        print("Check that the source file and destination folder exist.")
        return

    if destination.exists():
        print("A file already exists at the destination.")
        return

    # Verify with the user that the file should be moved to the specified location
    print(f"From: {source}")
    print(f"To:   {destination}")
    if input("Type MOVE to approve: ").strip() != "MOVE":
        return

    try:
        # Move the file to the new folder 
        source.rename(destination)
    except OSError as error:
        print(f"Move failed: {error}")
        return

    print(f"Moved to {destination}")

    

test_folder = Path(__file__).resolve().parent / "move_test"

entry = {
    "source": str(test_folder / "inbox" / "example.txt"),
    "destination": str(test_folder / "sorted" / "example.txt"),
}

move_one(entry)