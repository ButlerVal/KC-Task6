Secure Shopping Cart API

A FastAPI-based RESTful API for managing users, products, and shopping carts with JWT authentication.
Overview
This project provides a simple e-commerce API with user registration, authentication, product management, and cart functionality. It uses JSON Web Tokens (JWT) for secure authentication and stores data in JSON files (users.json, products.json, carts.json).
Features

User Registration: Register users with roles (admin or customer).
Authentication: Login to receive a JWT access token.
Product Management: Admins can add products; all users can view products.
Cart Management: Customers can add items to their cart and view cart contents.
Security: Passwords are hashed with bcrypt, and access is controlled via JWT.

Key Concepts

FastAPI: High-performance Python web framework for building APIs.
Pydantic Models: Ensures data validation and serialization (User, Product, CartItem).
JWT Authentication: Implements OAuth2 with JWT for secure access.
Role-based Access Control: Differentiates between admin and customer roles.
File-based Storage: Uses JSON files for data persistence with error handling.
Dependency Injection: Uses FastAPI's Depends for authentication and role verification.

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

POST /register/: Register a new user (admin or customer).
POST /login/: Authenticate and receive a JWT token.
POST /admin/add_product/: Add a new product (admin only).
GET /products/: List all products.
POST /cart/add/: Add an item to the user's cart.
GET /cart/: View the user's cart contents.

Testing with Postman
1. Register a New User

Method: POST
URL: http://127.0.0.1:8000/register/
Body (JSON):{
  "username": "customer1",
  "password": "securepassword123",
  "role": "customer"
}


Response (201 Created):{"message": "User registered successfully"}



2. Register an Admin User

Method: POST
URL: http://127.0.0.1:8000/register/
Body (JSON):{
  "username": "admin1",
  "password": "adminpassword123",
  "role": "admin"
}


Response (201 Created):{"message": "User registered successfully"}



3. Login to Get JWT Token

Method: POST
URL: http://127.0.0.1:8000/login/
Body (x-www-form-urlencoded):username: customer1
password: securepassword123


Response (200 OK):{
  "access_token": "<jwt-token>",
  "token_type": "bearer"
}



4. Add a Product (Admin Only)

Method: POST
URL: http://127.0.0.1:8000/admin/add_product/
Headers:Authorization: Bearer <admin-jwt-token>


Body (JSON):{
  "id": 1,
  "name": "Laptop",
  "price": 999.99,
  "description": "High-performance laptop"
}


Response (201 Created):{"message": "Product added successfully"}



5. List Products

Method: GET
URL: http://127.0.0.1:8000/products/
Response (200 OK):[
  {
    "id": 1,
    "name": "Laptop",
    "price": 999.99,
    "description": "High-performance laptop"
  }
]



6. Add Item to Cart

Method: POST
URL: http://127.0.0.1:8000/cart/add/
Headers:Authorization: Bearer <customer-jwt-token>


Body (JSON):{
  "product_id": 1,
  "quantity": 2
}


Response (201 Created):{"message": "Item added to cart"}



7. View Cart

Method: GET
URL: http://127.0.0.1:8000/cart/
Headers:Authorization: Bearer <customer-jwt-token>


Response (200 OK):[
  {
    "product_id": 1,
    "quantity": 2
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
├── products.json  # Product data storage (created automatically)
├── carts.json     # Cart data storage (created automatically)
└── README.md      # This file

Future Improvements

Add endpoints for updating/deleting products and cart items.
Implement a database for scalability.
Add input validation (e.g., positive quantities, price ranges).
Include refresh tokens for session management.
Add order creation and payment processing.
