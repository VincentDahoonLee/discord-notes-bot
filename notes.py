from pathlib import Path

directory = Path("./notes")

def notes_list():
    names = []
    for item in directory.iterdir():
        names += item.name



def new_note(note: str):
    

def read_note(note_name: str):
    