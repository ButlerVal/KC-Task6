from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from auth import hash_password, verify_password, create_access_token, get_current_username
from handler import create_student, verify_credentials, get_grades

from typing import List, Optional, Dict
from pydantic import BaseModel, Field

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from datetime import timedelta

app = FastAPI(title="Secure Student Portal API")

# Allow CORS (all origins for dev)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class RegisterIn(BaseModel):
    username: str = Field(..., min_length=3, max_length=64)
    password: str = Field(..., min_length=6, max_length=128)
    grades: Optional[List[Dict[str, str]]] = None

class Token(BaseModel):
    access_token: str
    token_type: str

class GradesOut(BaseModel):
    username: str
    grades: Optional[List[Dict[str, str]]] = None

@app.post("/register/", status_code=201)
async def register(payload: RegisterIn):
    hpw = hash_password(payload.password)
    try:
        create_student(username=payload.username, hashed_password=hpw, grades=payload.grades or [])
    except HTTPException:
        raise
    return {"username": payload.username}


@app.post("/login/", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    ok, _student = verify_credentials(form_data.username, form_data.password, verify_password)
    if not ok:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token({"sub": form_data.username}, expires_delta=timedelta(minutes=60))
    return {"access_token": token, "token_type": "bearer"}

@app.get("/grades/", response_model=GradesOut)
async def read_grades(username: str = Depends(get_current_username)):
    grades = get_grades(username)
    return {"username": username, "grades": grades}


@app.get("/health")
async def health():
    return {"status": "ok"}    