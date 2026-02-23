from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from passlib.context import CryptContext
import os

security = HTTPBasic()
pwd_context = CryptContext(schemes=["bcrypt"])
#print(pwd_context.hash("admin123"))

# You can store these in environment variables or a config file
# For demo, we hardcode a user; in production use env vars
USERNAME = os.getenv("AUTH_USERNAME", "admin")
PASSWORD_HASH = os.getenv("AUTH_PASSWORD_HASH")
# Remove the pwd_context.hash line

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

#def authenticate_user(credentials: HTTPBasicCredentials = Depends(security)):
    correct_username = credentials.username == USERNAME
    correct_password = verify_password(credentials.password, PASSWORD_HASH)
    if not (correct_username and correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username