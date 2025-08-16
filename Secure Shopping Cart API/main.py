from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from typing import List
from auth import get_current_user, get_admin_user, authenticate_user, create_access_token, get_password_hash
from utils import User, Product, CartItem, UserInDB, read_data, write_data, get_products, Token, add_product, get_cart, update_cart

# Initialize FastAPI application
app = FastAPI()

# Endpoints
@app.post("/register/", status_code=status.HTTP_201_CREATED)
async def register(user: User):
    """
    Register a new user with username, password, and role.

    Args:
        user (User): User data including username, password, and role.

    Returns:
        dict: Success message upon registration.

    Raises:
        HTTPException: If username already exists.
    """
    users = read_data("users.json")
    if user.username in users:
        raise HTTPException(status_code=400, detail="Username already exists")
    
    hashed_password = get_password_hash(user.password)
    new_user = UserInDB(
        username=user.username,
        hashed_password=hashed_password,
        role=user.role
    )
    users[user.username] = new_user.model_dump()
    write_data("users.json", users)
    return {"message": "User registered successfully"}

@app.post("/login/", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    Authenticate user and return a JWT token.

    Args:
        form_data (OAuth2PasswordRequestForm): Login credentials (username, password).

    Returns:
        Token: JWT access token and token type.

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

@app.post("/admin/add_product/", status_code=status.HTTP_201_CREATED)
async def add_new_product(product: Product, current_user: UserInDB = Depends(get_admin_user)):
    """
    Add a new product (admin only).

    Args:
        product (Product): Product data to add.
        current_user (UserInDB): Authenticated admin user.

    Returns:
        dict: Success message upon adding product.

    Raises:
        HTTPException: If user is not an admin.
    """
    add_product(product)
    return {"message": "Product added successfully"}

@app.get("/products/", response_model=List[Product])
async def list_products():
    """
    Retrieve a list of all products.

    Returns:
        List[Product]: List of all available products.
    """
    products = get_products()
    return [Product(**p) for p in products.values()]

@app.post("/cart/add/", status_code=status.HTTP_201_CREATED)
async def add_to_cart(item: CartItem, current_user: UserInDB = Depends(get_current_user)):
    """
    Add an item to the user's cart.

    Args:
        item (CartItem): Item to add (product_id and quantity).
        current_user (UserInDB): Authenticated user.

    Returns:
        dict: Success message upon adding item to cart.

    Raises:
        HTTPException: If product is not found.
    """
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
    """
    Retrieve the user's cart contents.

    Args:
        current_user (UserInDB): Authenticated user.

    Returns:
        List[CartItem]: List of items in the user's cart.
    """
    return get_cart(current_user.username)