Notes API
A FastAPI-based RESTful API for user authentication and note management with JWT authentication.
Overview
This project provides a simple API for user registration, authentication, and note management. Users can register, log in to receive a JWT token, and create or view their personal notes. Data is stored in JSON files (users.json, notes.json) for simplicity.
Features

User Registration: Register users with username and password.
Authentication: Login to receive a JWT access token.
Note Management: Create and retrieve personal notes for authenticated users.
Security: Passwords are hashed with bcrypt, and access is controlled via JWT.

Key Concepts

FastAPI: High-performance Python web framework for building APIs.
Pydantic Models: Ensures data validation and serialization (User, NoteCreate, NoteResponse, Token).
JWT Authentication: Implements OAuth2 with JWT for secure access.
Password Hashing: Uses passlib with bcrypt for secure password storage.
Dependency Injection: Uses FastAPI's Depends for authentication checks.
File-based Storage: Persists data in JSON files with error handling.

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

POST /register/: Register a new user.
POST /login/: Authenticate and receive a JWT token.
POST /notes/: Create a new note for the authenticated user.
GET /notes/: Retrieve all notes for the authenticated user.

Testing with Postman
1. Register a New User

Method: POST
URL: http://127.0.0.1:8000/register/
Body (JSON):{
  "username": "user1",
  "password": "securepassword123"
}


Response (201 Created):{"message": "User registered successfully"}



2. Login to Get JWT Token

Method: POST
URL: http://127.0.0.1:8000/login/
Body (JSON):{
  "username": "user1",
  "password": "securepassword123"
}


Response (200 OK):{
  "access_token": "<jwt-token>",
  "token_type": "bearer"
}



3. Create a Note

Method: POST
URL: http://127.0.0.1:8000/notes/
Headers:Authorization: Bearer <jwt-token>


Body (JSON):{
  "title": "My First Note",
  "content": "This is a test note."
}


Response (201 Created):{
  "id": "<uuid>",
  "title": "My First Note",
  "content": "This is a test note.",
  "date": "<iso-timestamp>"
}



4. Get User Notes

Method: GET
URL: http://127.0.0.1:8000/notes/
Headers:Authorization: Bearer <jwt-token>


Response (200 OK):[
  {
    "id": "<uuid>",
    "title": "My First Note",
    "content": "This is a test note.",
    "date": "<iso-timestamp>"
  }
]



Security Notes

Change SECRET_KEY: Update SECRET_KEY in auth.py with a secure value in production.
File-based Storage: JSON files are used for simplicity. Use a database (e.g., PostgreSQL) in production.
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
├── auth.py        # Authentication logic and utilities
├── utils.py       # Data models and file operations
├── users.json     # User data storage (created automatically)
├── notes.json     # Notes data storage (created automatically)
└── README.md      # This file

Future Improvements

Add endpoints for updating/deleting notes.
Implement a database for scalability.
Add input validation (e.g., title/content length limits).
Include refresh tokens for session management.
