import json
import os
import uuid
from fastapi import HTTPException
from typing import Optional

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

# Application management
def read_applications():
    return read_data("applications.json")

def write_applications(applications):
    write_data("applications.json", applications)

def add_application(username: str, application: dict):
    applications = read_applications()
    user_apps = applications.get(username, [])
    user_apps.append(application)
    applications[username] = user_apps
    write_applications(applications)
def get_user_applications(username: str, status_filter: Optional[str] = None):
    applications = read_applications()
    user_apps = applications.get(username, [])
    
    if status_filter:
        return [app for app in user_apps if app["status"].lower() == status_filter.lower()]
    
    return user_apps
    return user_apps