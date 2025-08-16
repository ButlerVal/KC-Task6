Job Application Tracker API

A FastAPI-based RESTful API for user authentication and job application management with JWT authentication.
Overview
This project provides a simple API for user registration, authentication, and tracking job applications. Users can register, log in to receive a JWT token, and manage their job applications (add and retrieve). Data is stored in JSON files (users.json, applications.json) for simplicity.
Features

User Registration: Register users with username and password.
Authentication: Login to receive a JWT access token.
Job Application Management: Create and retrieve job applications with status filtering.
Security: Passwords are hashed with bcrypt, and access is controlled via JWT.

Key Concepts

FastAPI: High-performance Python web framework for building APIs.
Pydantic Models: Ensures data validation and serialization (User, JobApplication, Token).
JWT Authentication: Uses OAuth2 with JWT for secure access control.
Password Hashing: Employs passlib with bcrypt for secure password storage.
Dependency Injection: Uses FastAPI's Depends for authentication checks.
File-based Storage: Persists data in JSON files with error handling.
Data Validation: Uses Pydantic's Field with regex for date format and Literal for status.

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
POST /applications/: Add a new job application for the authenticated user.
GET /applications/: Retrieve job applications, optionally filtered by status.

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



3. Add a Job Application

Method: POST
URL: http://127.0.0.1:8000/applications/
Headers:Authorization: Bearer <jwt-token>


Body (JSON):{
  "job_title": "Software Engineer",
  "company": "Tech Corp",
  "date_applied": "2025-08-16",
  "status": "open"
}


Response (201 Created):{
  "message": "Application added successfully",
  "id": "<uuid>"
}



4. Get Job Applications (All)

Method: GET
URL: http://127.0.0.1:8000/applications/
Headers:Authorization: Bearer <jwt-token>


Response (200 OK):[
  {
    "id": "<uuid>",
    "job_title": "Software Engineer",
    "company": "Tech Corp",
    "date_applied": "2025-08-16",
    "status": "open"
  }
]



5. Get Job Applications (Filtered by Status)

Method: GET
URL: http://127.0.0.1:8000/applications/?status=open
Headers:Authorization: Bearer <jwt-token>


Response (200 OK):[
  {
    "id": "<uuid>",
    "job_title": "Software Engineer",
    "company": "Tech Corp",
    "date_applied": "2025-08-16",
    "status": "open"
  }
]



Security Notes

Change SECRET_KEY: Update SECRET_KEY in auth.py with a secure value in production.
File-based Storage: JSON files are used for simplicity. Use a database (e.g., PostgreSQL) in production.
HTTPS: Deploy with HTTPS to secure token transmission.
Timezone Issue: The create_access_token function uses datetime.utcnow() (deprecated). Consider updating to datetime.now(timezone.utc) in production.

Running Tests

Start the Server:
uvicorn main:app --reload


Import into Postman:

Create a new Postman collection.
Add the above requests with appropriate headers and body.
Test each endpoint to verify functionality.



Project Structure
project/
├── main.py           # Main FastAPI application
├── auth.py          # Authentication logic and utilities
├── utils.py         # Data models and file operations
├── users.json       # User data storage (created automatically)
├── applications.json # Application data storage (created automatically)
└── README.md        # This file

Future Improvements

Add endpoints for updating/deleting applications.
Implement a database for scalability.
Add more validation (e.g., date format validation beyond regex).
Include refresh tokens for session management.
