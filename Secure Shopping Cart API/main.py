from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import List, Optional
import json
import os
from auth import get_current_user, get_admin_user, authenticate_user, create_access_token, get_password_hash

app = FastAPI()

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

# Endpoints
@app.post("/register/", status_code=status.HTTP_201_CREATED)
async def register(user: User):
    users = read_data("users.json")
    if user.username in users:
        raise HTTPException(status_code=400, detail="Username already exists")
    
    hashed_password = get_password_hash(user.password)
    new_user = UserInDB(
        username=user.username,
        hashed_password=hashed_password,
        role=user.role
    )
    users[user.username] = new_user.dict()
    write_data("users.json", users)
    return {"message": "User registered successfully"}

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

@app.post("/admin/add_product/", status_code=status.HTTP_201_CREATED)
async def add_new_product(product: Product, current_user: UserInDB = Depends(get_admin_user)):
    add_product(product)
    return {"message": "Product added successfully"}

@app.get("/products/", response_model=List[Product])
async def list_products():
    products = get_products()
    return [Product(**p) for p in products.values()]

@app.post("/cart/add/", status_code=status.HTTP_201_CREATED)
async def add_to_cart(item: CartItem, current_user: UserInDB = Depends(get_current_user)):
    # Verify product exists
    products = get_products()
    if str(item.product_id) not in products:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Get current cart
    cart = get_cart(current_user.username)
    cart_items = [CartItem(**item) for item in cart]
    
    # Update or add item
    found = False
    for cart_item in cart_items:
        if cart_item.product_id == item.product_id:
            cart_item.quantity += item.quantity
            found = True
            break
    
    if not found:
        cart_items.append(item)
    
    # Save updated cart
    update_cart(current_user.username, cart_items)
    return {"message": "Item added to cart"}

@app.get("/cart/", response_model=List[CartItem])
async def view_cart(current_user: UserInDB = Depends(get_current_user)):
    return get_cart(current_user.username)
