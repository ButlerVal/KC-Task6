import json
import os
from fastapi import HTTPException
from typing import Optional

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

# Application management
def read_applications():
    """
    Read job application data from applications.json.

    Returns:
        dict: Dictionary of applications with usernames as keys.
    """
    return read_data("applications.json")

def write_applications(applications):
    """
    Write job application data to applications.json.

    Args:
        applications (dict): Application data to write.
    """
    write_data("applications.json", applications)

def add_application(username: str, application: dict):
    """
    Add a job application to a user's application list.

    Args:
        username (str): Username of the user.
        application (dict): Application data to add.
    """
    applications = read_applications()
    user_apps = applications.get(username, [])
    user_apps.append(application)
    applications[username] = user_apps
    write_applications(applications)

def get_user_applications(username: str, status_filter: Optional[str] = None):
    """
    Retrieve job applications for a user, optionally filtered by status.

    Args:
        username (str): Username of the user.
        status_filter (Optional[str]): Filter applications by status (e.g., "open", "closed").

    Returns:
        list: List of user's applications, filtered by status if provided.
    """
    applications = read_applications()
    user_apps = applications.get(username, [])
    
    if status_filter:
        return [app for app in user_apps if app["status"].lower() == status_filter.lower()]
    
    return user_apps