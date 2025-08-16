from fastapi import FastAPI, HTTPException, Depends, status
from pydantic import BaseModel
from typing import List
import uuid, json, os
from datetime import datetime, timezone
from auth import authenticate_user, create_access_token, get_current_user, get_password_hash
from utils import read_users, write_users, add_note, get_user_notes

# Initialize FastAPI application
app = FastAPI()

# Pydantic models
class User(BaseModel):
    """Model for user registration data."""
    username: str
    password: str

class NoteCreate(BaseModel):
    """Model for creating a new note."""
    title: str
    content: str

class NoteResponse(BaseModel):
    """Model for note response data."""
    id: str
    title: str
    content: str
    date: str

class Token(BaseModel):
    """Model for JWT token response."""
    access_token: str
    token_type: str

# Initialize data files
def initialize_data_files():
    """
    Initialize JSON data files if they don't exist.

    Creates empty users.json and notes.json files if not present.
    """
    for filename in ["users.json", "notes.json"]:
        if not os.path.exists(filename):
            with open(filename, "w") as f:
                json.dump({}, f)

# API endpoints
@app.post("/register/", status_code=status.HTTP_201_CREATED)
async def register(user: User):
    """
    Register a new user with username and password.

    Args:
        user (User): User data including username and password.

    Returns:
        dict: Success message upon registration.

    Raises:
        HTTPException: If username already exists.
    """
    users = read_users()
    if user.username in users:
        raise HTTPException(status_code=400, detail="Username already exists")
    
    hashed_password = get_password_hash(user.password)
    users[user.username] = {
        "username": user.username,
        "hashed_password": hashed_password
    }
    write_users(users)
    return {"message": "User registered successfully"}

@app.post("/login/", response_model=Token)
async def login(user: User):
    """
    Authenticate user and return a JWT token.

    Args:
        user (User): User credentials (username and password).

    Returns:
        Token: JWT access token and token type.

    Raises:
        HTTPException: If authentication fails.
    """
    authenticated_user = authenticate_user(user.username, user.password)
    if not authenticated_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": authenticated_user["username"]})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/notes/", status_code=status.HTTP_201_CREATED, response_model=NoteResponse)
async def create_note(
    note: NoteCreate, 
    current_user: dict = Depends(get_current_user)
):
    """
    Create a new note for the authenticated user.

    Args:
        note (NoteCreate): Note data (title and content).
        current_user (dict): Authenticated user data.

    Returns:
        NoteResponse: Created note with ID and timestamp.
    """
    note_data = note.model_dump()
    note_data["id"] = str(uuid.uuid4())
    note_data["date"] = datetime.now(timezone.utc).isoformat()
    
    add_note(current_user["username"], note_data)
    return note_data

@app.get("/notes/", response_model=List[NoteResponse])
async def get_notes(current_user: dict = Depends(get_current_user)):
    """
    Retrieve all notes for the authenticated user.

    Args:
        current_user (dict): Authenticated user data.

    Returns:
        List[NoteResponse]: List of user's notes.
    """
    return get_user_notes(current_user["username"])