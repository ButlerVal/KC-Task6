Student Management API

A FastAPI-based application for managing student registrations and grades with JWT authentication.
Overview
This project is a RESTful API built with FastAPI, designed to handle student registration, authentication, and grade management. It uses JSON Web Tokens (JWT) for secure authentication and stores data in a JSON file (students.json).
Features

Student Registration: Create new student accounts with username, password, and optional grades.
Authentication: Login with username and password to receive a JWT access token.
Grade Management: Authenticated users can view their grades.
Data Persistence: Stores student data in a JSON file.
Security: Passwords are hashed using bcrypt, and authentication is handled via OAuth2 with JWT.

Key Concepts

FastAPI: A modern, fast, web framework for building APIs with Python 3.7+.
Pydantic Models: Used for data validation and serialization (Student, GradeItem, Token).
JWT Authentication: Implements OAuth2 with JWT tokens for secure access control.
Password Hashing: Uses passlib with bcrypt for secure password storage.
Dependency Injection: Utilizes FastAPI's Depends for authentication checks (get_current_user).
File-based Storage: Persists data in a JSON file with error handling for file operations.

Prerequisites

Python 3.7+
pip for installing dependencies

Setup

Clone the Repository:
git clone <repository-url>
cd <repository-directory>


Install Dependencies:
pip install fastapi uvicorn python-jose[cryptography] passlib[bcrypt] python-multipart


Run the Application:
uvicorn main:app --reload

The API will be available at http://127.0.0.1:8000.


API Endpoints

POST /register/: Register a new student.
POST /login/: Authenticate and receive a JWT token.
GET /grades/: Retrieve grades for the authenticated user.

Testing with Postman
1. Register a New Student

Method: POST
URL: http://127.0.0.1:8000/register/
Body (JSON):{
  "username": "student1",
  "password": "securepassword123",
  "grades": [
    {"subject": "Math", "grade": 85.5, "term": "Fall 2025"},
    {"subject": "Science", "grade": 90.0, "term": "Fall 2025"}
  ]
}


Response (201 Created):{"message": "Student registered successfully"}



2. Login to Get JWT Token

Method: POST
URL: http://127.0.0.1:8000/login/
Body (x-www-form-urlencoded):username: student1
password: securepassword123


Response (200 OK):{
  "access_token": "<jwt-token>",
  "token_type": "bearer"
}



3. Get Grades (Authenticated)

Method: GET
URL: http://127.0.0.1:8000/grades/
Headers:Authorization: Bearer <jwt-token>


Response (200 OK):{
  "grades": [
    {"subject": "Math", "grade": 85.5, "term": "Fall 2025"},
    {"subject": "Science", "grade": 90.0, "term": "Fall 2025"}
  ]
}



Security Notes

Change the SECRET_KEY: Update SECRET_KEY in main.py with a secure value in production.
File-based Storage: The JSON file (students.json) is used for simplicity. In production, use a database like PostgreSQL.
HTTPS: Deploy with HTTPS to secure token transmission.

Running Tests

Start the Server:
uvicorn main:app --reload


Import into Postman:

Create a new Postman collection.
Add the above requests with appropriate headers and body.
Test each endpoint to verify functionality.



Project Structure
project/
├── main.py         # Main FastAPI application
├── students.json   # Data storage file (created automatically)
└── README.md       # This file

Future Improvements

Add endpoints for updating/deleting grades.
Implement a proper database (e.g., SQLite, PostgreSQL).
Add input validation for grades (e.g., grade range 0-100).
Include refresh tokens for session management.
