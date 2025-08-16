from pydantic import BaseModel
from typing import List, Optional
import json
import os
from fastapi import HTTPException

# Data models
class User(BaseModel):
    """Model for user registration data."""
    username: str
    password: str
    role: str  # "admin" or "customer"

class Product(BaseModel):
    """Model for product data."""
    id: int
    name: str
    price: float
    description: Optional[str] = None

class CartItem(BaseModel):
    """Model for cart item data."""
    product_id: int
    quantity: int

class UserInDB(BaseModel):
    """Model for stored user data with hashed password."""
    username: str
    hashed_password: str
    role: str

class Token(BaseModel):
    """Model for JWT token response."""
    access_token: str
    token_type: str

# File operations with error handling
def read_data(filename: str):
    """
    Read data from a JSON file.

    Args:
        filename (str): Name of the JSON file to read.

    Returns:
        dict: Data read from the file, or empty dict if file doesn't exist.

    Raises:
        HTTPException: If there's an error reading the file.
    """
    try:
        if not os.path.exists(filename):
            return {}  # Return empty dict if file doesn't exist
        with open(filename, "r") as file:
            return json.load(file)
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Error reading {filename}: {str(e)}"
        )

def write_data(filename: str, data):
    """
    Write data to a JSON file.

    Args:
        filename (str): Name of the JSON file to write to.
        data: Data to write to the file.

    Raises:
        HTTPException: If there's an error writing to the file.
    """
    try:
        with open(filename, "w") as file:
            json.dump(data, file, indent=2)
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Error saving {filename}: {str(e)}"
        )

# User management
def get_user(username: str) -> Optional[UserInDB]:
    """
    Retrieve user data by username.

    Args:
        username (str): Username to look up.

    Returns:
        Optional[UserInDB]: User data if found, None otherwise.
    """
    users = read_data("users.json")
    if username in users:
        return UserInDB(**users[username])
    return None

# Product management
def get_products():
    """
    Retrieve all products from products.json.

    Returns:
        dict: Dictionary of products with product IDs as keys.
    """
    return read_data("products.json")

def add_product(product: Product):
    """
    Add a new product to products.json.

    Args:
        product (Product): Product data to add.

    Raises:
        HTTPException: If product ID already exists.
    """
    products = get_products()
    if str(product.id) in products:
        raise HTTPException(status_code=400, detail="Product ID already exists")
    products[str(product.id)] = product.model_dump()
    write_data("products.json", products)

# Cart management
def get_cart(username: str):
    """
    Retrieve a user's cart contents.

    Args:
        username (str): Username of the user.

    Returns:
        list: List of cart items for the user.
    """
    carts = read_data("carts.json")
    return carts.get(username, [])

def update_cart(username: str, cart: List[CartItem]):
    """
    Update a user's cart in carts.json.

    Args:
        username (str): Username of the user.
        cart (List[CartItem]): Updated cart items.
    """
    carts = read_data("carts.json")
    carts[username] = [item.model_dump() for item in cart]
    write_data("carts.json", carts)