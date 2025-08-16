from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from pydantic import BaseModel
from typing import Optional
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta, timezone
import json
import os

# Security constants
SECRET_KEY = "your-secret-key"  # Change this in production
ALGORITHM = "HS256"  # JWT algorithm for token encoding
ACCESS_TOKEN_EXPIRE_MINUTES = 30  # Token expiration time in minutes

# Initialize FastAPI app and security components
app = FastAPI()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Pydantic models
class GradeItem(BaseModel):
    """Model representing a single grade entry for a student."""
    subject: str
    grade: float
    term: str

class StudentRegister(BaseModel):
    """Model for student registration data."""
    username: str
    password: str
    grades: list[GradeItem] = []  # Optional list of grades during registration

class Student(BaseModel):
    """Model representing a student with their credentials and grades."""
    username: str
    hashed_password: str
    grades: list[GradeItem] = []

class Token(BaseModel):
    """Model for JWT token response."""
    access_token: str
    token_type: str

# File operations with error handling
def read_students() -> dict[str, Student]:
    """
    Read student data from students.json file.

    Returns:
        dict[str, Student]: Dictionary of students with username as key.
    
    Raises:
        HTTPException: If there's an error reading the file.
    """
    try:
        if not os.path.exists("students.json"):
            return {}  # Return empty dict if file doesn't exist
        with open("students.json", "r") as file:
            data = json.load(file)
            students = {}
            for username, student_data in data.items():
                # Handle both new and old formats
                if "grades" in student_data:
                    grades = [GradeItem(**grade) for grade in student_data["grades"]]
                else:
                    grades = []
                
                students[username] = Student(
                    username=username,
                    hashed_password=student_data["hashed_password"],
                    grades=grades
                )
            return students
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Error reading student data: {str(e)}"
        )

def write_students(students: dict[str, Student]):
    """
    Write student data to students.json file.

    Args:
        students (dict[str, Student]): Dictionary of students to save.
    
    Raises:
        HTTPException: If there's an error writing to the file.
    """
    try:
        with open("students.json", "w") as file:
            json_data = {}
            for username, student in students.items():
                json_data[username] = {
                    "username": student.username,
                    "hashed_password": student.hashed_password,
                    "grades": [grade.dict() for grade in student.grades]
                }
            json.dump(json_data, file, indent=2)
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Error saving student data: {str(e)}"
        )

# Authentication utilities
def verify_password(plain_pwd, hashed_pwd):
    """
    Verify if plain password matches hashed password.

    Args:
        plain_pwd (str): Plain text password.
        hashed_pwd (str): Hashed password to compare against.

    Returns:
        bool: True if passwords match, False otherwise.
    """
    return pwd_context.verify(plain_pwd, hashed_pwd)

def get_password_hash(password):
    """
    Generate hashed password from plain text.

    Args:
        password (str): Plain text password.

    Returns:
        str: Hashed password.
    """
    return pwd_context.hash(password)

def authenticate_user(username: str, password: str) -> Optional[Student]:
    """
    Authenticate user by checking username and password.

    Args:
        username (str): User's username.
        password (str): User's plain text password.

    Returns:
        Optional[Student]: Student object if authenticated, None otherwise.
    """
    students = read_students()
    if username not in students:
        return None
    student = students[username]
    if not verify_password(password, student.hashed_password):
        return None
    return student

def create_access_token(data: dict) -> str:
    """
    Create JWT access token with expiration.

    Args:
        data (dict): Data to encode in the token.

    Returns:
        str: Encoded JWT token.
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

async def get_current_user(token: str = Depends(oauth2_scheme)) -> Student:
    """
    Get current user from JWT token.

    Args:
        token (str): JWT token from request.

    Returns:
        Student: Authenticated student object.

    Raises:
        HTTPException: If token is invalid or user not found.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid authentication credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: Optional[str] = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    students = read_students()
    if username not in students:
        raise credentials_exception
    return students[username]

# API endpoints
@app.post("/register/", status_code=status.HTTP_201_CREATED)
async def register(student: StudentRegister):
    """
    Register a new student with username, password, and optional grades.

    Args:
        student (StudentRegister): Student registration data.

    Returns:
        dict: Success message.

    Raises:
        HTTPException: If username already exists.
    """
    students = read_students()
    if student.username in students:
        raise HTTPException(status_code=400, detail="Username already exists")
    
    hashed_password = get_password_hash(student.password)
    new_student = Student(
        username=student.username,
        hashed_password=hashed_password,
        grades=student.grades  # Store provided grades
    )
    students[student.username] = new_student
    write_students(students)
    return {"message": "Student registered successfully"}

@app.post("/login/", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    Authenticate user and return JWT token.

    Args:
        form_data (OAuth2PasswordRequestForm): Login credentials.

    Returns:
        Token: JWT token and token type.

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
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/grades/")
async def get_grades(current_user: Student = Depends(get_current_user)):
    """
    Retrieve grades for authenticated user.

    Args:
        current_user (Student): Authenticated student object.

    Returns:
        dict: List of user's grades.
    """
    return {"grades": [grade.model_dump() for grade in current_user.grades]}