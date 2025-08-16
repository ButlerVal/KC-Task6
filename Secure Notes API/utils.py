import json
import os
from fastapi import HTTPException

# File operations with error handling
def read_data(filename: str):
    """
    Read data from a JSON file.

    Args:
        filename (str): Name of the JSON file to read.

    Returns:
        dict: Data read from the file, or empty dict if file doesn't exist.

    Raises:
        HTTPException: If there's an error reading the file.
    """
    try:
        if not os.path.exists(filename):
            return {}  # Return empty dict if file doesn't exist
        with open(filename, "r") as file:
            return json.load(file)
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Error reading {filename}: {str(e)}"
        )

def write_data(filename: str, data):
    """
    Write data to a JSON file.

    Args:
        filename (str): Name of the JSON file to write to.
        data: Data to write to the file.

    Raises:
        HTTPException: If there's an error writing to the file.
    """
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
    """
    Read user data from users.json.

    Returns:
        dict: Dictionary of users with usernames as keys.
    """
    return read_data("users.json")

def write_users(users):
    """
    Write user data to users.json.

    Args:
        users (dict): User data to write.
    """
    write_data("users.json", users)

# Notes management
def read_notes():
    """
    Read notes data from notes.json.

    Returns:
        dict: Dictionary of notes with usernames as keys.
    """
    return read_data("notes.json")

def write_notes(notes):
    """
    Write notes data to notes.json.

    Args:
        notes (dict): Notes data to write.
    """
    write_data("notes.json", notes)

def add_note(username: str, note: dict):
    """
    Add a note to a user's note list.

    Args:
        username (str): Username of the user.
        note (dict): Note data to add.
    """
    notes = read_notes()
    user_notes = notes.get(username, [])
    user_notes.append(note)
    notes[username] = user_notes
    write_notes(notes)
    
def get_user_notes(username: str):
    """
    Retrieve all notes for a user.

    Args:
        username (str): Username of the user.

    Returns:
        list: List of notes for the user.
    """
    notes = read_notes()
    return notes.get(username, [])