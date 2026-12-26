
import re


COURSE_CODE = re.compile(r"\bECE[\s_-]*(\d{3})\b", re.IGNORECASE)

def build_course_lookup(term_folder):
    course_lookup = {} #Dictionary that uses course numbers as keys to store the path of specified folders

    # Loop to store course file path's in a dictionary with course code as key
    for folder in term_folder.iterdir():

        #Check if this is a folder and if it matches the course-code pattern
        if folder.is_dir():
            match = COURSE_CODE.fullmatch(folder.name)
            if match:
                course_code = match.group(1)
                course_lookup[course_code] = folder

    return course_lookup

# Function that extracts the the course numbers that appear in this text
def find_course_codes(text):
    return set(COURSE_CODE.findall(text))