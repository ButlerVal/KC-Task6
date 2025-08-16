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
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

app = FastAPI()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Pydantic models
class GradeItem(BaseModel):
    subject: str
    grade: float
    term: str

class StudentRegister(BaseModel):
    username: str
    password: str
    grades: list[GradeItem] = []  # Added grades to registration

class Student(BaseModel):
    username: str
    hashed_password: str
    grades: list[GradeItem] = []

class Token(BaseModel):
    access_token: str
    token_type: str

# File operations with error handling
def read_students() -> dict[str, Student]:
    try:
        if not os.path.exists("students.json"):
            return {}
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
    return pwd_context.verify(plain_pwd, hashed_pwd)

def get_password_hash(password):
    return pwd_context.hash(password)

def authenticate_user(username: str, password: str) -> Optional[Student]:
    students = read_students()
    if username not in students:
        return None
    student = students[username]
    if not verify_password(password, student.hashed_password):
        return None
    return student

def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

async def get_current_user(token: str = Depends(oauth2_scheme)) -> Student:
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
    return {"grades": [grade.model_dump() for grade in current_user.grades]}

