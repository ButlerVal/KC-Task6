import json
import os
from fastapi import HTTPException

# File operations with error handling
def read_data(filename: str):
    try:
        if not os.path.exists(filename):
            return {}
        with open(filename, "r") as file:
            return json.load(file)
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Error reading {filename}: {str(e)}"
        )

def write_data(filename: str, data):
    try:
        with open(filename, "w") as file:
            json.dump(data, file, indent=2)
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Error saving {filename}: {str(e)}"
        )

# User management
def read_users():
    return read_data("users.json")

def write_users(users):
    write_data("users.json", users)

# Notes management
def read_notes():
    return read_data("notes.json")

def write_notes(notes):
    write_data("notes.json", notes)

def add_note(username: str, note: dict):
    notes = read_notes()
    user_notes = notes.get(username, [])
    user_notes.append(note)
    notes[username] = user_notes
    write_notes(notes)
    
def get_user_notes(username: str):
    notes = read_notes()
    return notes.get(username, [])