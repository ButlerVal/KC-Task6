from fastapi import FastAPI, HTTPException, Depends, status, Query
from pydantic import BaseModel, Field
from typing import List, Optional, Literal
import uuid
import json, os
from auth import authenticate_user, create_access_token, get_current_user, get_password_hash
from utils import read_users, write_users, add_application, get_user_applications

app = FastAPI()

# Pydantic models
class User(BaseModel):
    username: str
    password: str

class JobApplication(BaseModel):
    job_title: str
    company: str
    date_applied: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    status: Literal["open", "closed"]

class Token(BaseModel):
    access_token: str
    token_type: str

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
async def login(form_data: User):
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": user["username"]})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/applications/", status_code=status.HTTP_201_CREATED)
async def add_job_application(
    application: JobApplication, 
    current_user: dict = Depends(get_current_user)
):
    app_data = application.model_dump()
    app_data["id"] = str(uuid.uuid4())  # Add unique ID
    
    add_application(current_user["username"], app_data)
    return {"message": "Application added successfully", "id": app_data["id"]}

@app.get("/applications/", response_model=List[dict])
async def get_job_applications(
    status: Optional[Literal["open", "closed"]] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    return get_user_applications(current_user["username"], status)

# Initialize data files
def initialize_data_files():
    for filename in ["users.json", "applications.json"]:
        if not os.path.exists(filename):
            with open(filename, "w") as f:
                json.dump({}, f)

