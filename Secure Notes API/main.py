from fastapi import FastAPI, HTTPException, Depends, status
from pydantic import BaseModel
from typing import List, Optional
import uuid, json, os
from datetime import datetime, timezone
from auth import authenticate_user, create_access_token, get_current_user, get_password_hash
from utils import read_users, write_users, add_note, get_user_notes

app = FastAPI()

# Pydantic models
class User(BaseModel):
    username: str
    password: str

class NoteCreate(BaseModel):
    title: str
    content: str

class NoteResponse(BaseModel):
    id: str
    title: str
    content: str
    date: str

class Token(BaseModel):
    access_token: str
    token_type: str

# Initialize data files
def initialize_data_files():
    for filename in ["users.json", "notes.json"]:
        if not os.path.exists(filename):
            with open(filename, "w") as f:
                json.dump({}, f)

# API endpoints
@app.post("/register/", status_code=status.HTTP_201_CREATED)
async def register(user: User):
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
    note_data = note.model_dump()
    note_data["id"] = str(uuid.uuid4())
    note_data["date"] = datetime.now(timezone.utc).isoformat()
    
    add_note(current_user["username"], note_data)
    return note_data

@app.get("/notes/", response_model=List[NoteResponse])
async def get_notes(current_user: dict = Depends(get_current_user)):
    return get_user_notes(current_user["username"])
