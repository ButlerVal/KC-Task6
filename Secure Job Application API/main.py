from fastapi import FastAPI, HTTPException, Depends, status, Query
from pydantic import BaseModel, Field
from typing import List, Optional, Literal
import uuid
import json, os
from auth import authenticate_user, create_access_token, get_current_user, get_password_hash
from utils import read_users, write_users, add_application, get_user_applications

# Initialize FastAPI application
app = FastAPI()

# Pydantic models
class User(BaseModel):
    """Model for user registration data."""
    username: str
    password: str

class JobApplication(BaseModel):
    """Model for job application data."""
    job_title: str
    company: str
    date_applied: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    status: Literal["open", "closed"]

class Token(BaseModel):
    """Model for JWT token response."""
    access_token: str
    token_type: str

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
async def login(form_data: User):
    """
    Authenticate user and return a JWT token.

    Args:
        form_data (User): User credentials (username and password).

    Returns:
        Token: JWT access token and token type.

    Raises:
        HTTPException: If authentication fails.
    """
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
    """
    Add a new job application for the authenticated user.

    Args:
        application (JobApplication): Job application data.
        current_user (dict): Authenticated user data.

    Returns:
        dict: Success message and application ID.
    """
    app_data = application.model_dump()
    app_data["id"] = str(uuid.uuid4())  # Add unique ID
    
    add_application(current_user["username"], app_data)
    return {"message": "Application added successfully", "id": app_data["id"]}

@app.get("/applications/", response_model=List[dict])
async def get_job_applications(
    status: Optional[Literal["open", "closed"]] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """
    Retrieve job applications for the authenticated user, optionally filtered by status.

    Args:
        status (Optional[Literal["open", "closed"]]): Filter applications by status.
        current_user (dict): Authenticated user data.

    Returns:
        List[dict]: List of user's job applications.
    """
    return get_user_applications(current_user["username"], status)

# Initialize data files
def initialize_data_files():
    """
    Initialize JSON data files if they don't exist.

    Creates empty users.json and applications.json files if not present.
    """
    for filename in ["users.json", "applications.json"]:
        if not os.path.exists(filename):
            with open(filename, "w") as f:
                json.dump({}, f)