from pydantic import BaseModel
from typing import List, Optional
import json
import os
from fastapi import  HTTPException


# Data models
class User(BaseModel):
    username: str
    password: str
    role: str  # "admin" or "customer"

class Product(BaseModel):
    id: int
    name: str
    price: float
    description: Optional[str] = None

class CartItem(BaseModel):
    product_id: int
    quantity: int

class UserInDB(BaseModel):
    username: str
    hashed_password: str
    role: str

class Token(BaseModel):
    access_token: str
    token_type: str

# File operations with error handling
def read_data(filename: str):
    try:
        if not os.path.exists(filename):
            return {}
        with open(filename, "r") as file:
            return json.load(file)
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Error reading {filename}: {str(e)}"
        )

def write_data(filename: str, data):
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
    users = read_data("users.json")
    if username in users:
        return UserInDB(**users[username])
    return None

# Product management
def get_products():
    return read_data("products.json")

def add_product(product: Product):
    products = get_products()
    if str(product.id) in products:
        raise HTTPException(status_code=400, detail="Product ID already exists")
    products[str(product.id)] = product.model_dump()
    write_data("products.json", products)

# Cart management
def get_cart(username: str):
    carts = read_data("carts.json")
    return carts.get(username, [])

def update_cart(username: str, cart: List[CartItem]):
    carts = read_data("carts.json")
    carts[username] = [item.model_dump() for item in cart]
    write_data("carts.json", carts)