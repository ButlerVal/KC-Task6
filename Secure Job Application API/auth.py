from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from datetime import datetime, timedelta, timezone
from utils import read_users

# Security constants
SECRET_KEY = "your-secure-secret-key"  # Change in production
ALGORITHM = "HS256"  # JWT algorithm for token encoding
ACCESS_TOKEN_EXPIRE_MINUTES = 30  # Token expiration time in minutes

# Initialize OAuth2 and password hashing
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password, hashed_password):
    """
    Verify if plain password matches hashed password.

    Args:
        plain_password (str): Plain text password.
        hashed_password (str): Hashed password to compare against.

    Returns:
        bool: True if passwords match, False otherwise.
    """
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    """
    Generate hashed password from plain text.

    Args:
        password (str): Plain text password.

    Returns:
        str: Hashed password.
    """
    return pwd_context.hash(password)

def authenticate_user(username: str, password: str):
    """
    Authenticate user by checking username and password.

    Args:
        username (str): User's username.
        password (str): User's plain text password.

    Returns:
        dict or False: User data if authenticated, False otherwise.
    """
    users = read_users()
    if username not in users:
        return False
    user = users[username]
    if not verify_password(password, user["hashed_password"]):
        return False
    return user

def create_access_token(data: dict):
    """
    Create JWT access token with expiration.

    Args:
        data (dict): Data to encode in the token.

    Returns:
        str: Encoded JWT token.
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

async def get_current_user(token: str = Depends(oauth2_scheme)):
    """
    Get current user from JWT token.

    Args:
        token (str): JWT token from request.

    Returns:
        dict: Authenticated user data.

    Raises:
        HTTPException: If token is invalid or user not found.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid authentication credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if not isinstance(username, str) or username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    users = read_users()
    if username not in users:
        raise credentials_exception
    return users[username]