from datetime import datetime,timedelta,timezone
from fastapi import HTTPException
from dotenv import load_dotenv
import jwt
import os

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY_EMAIL")
ALGORITHM = "HS256"

def create_token(email : str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=30)
    payload = {
        "sub" : email,
        "type" : "email_verification",
        "exp" : expire
    }
    return jwt.encode(payload,SECRET_KEY,algorithm=ALGORITHM)

def decode_token(token:str) -> str:
    try:
        payload = jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        if payload["type"] != "email_verification":
            raise HTTPException(status_code=400, detail="Invalid token type")
        email: str|None = payload["sub"]
        if not email:
            raise HTTPException(status_code=400, detail="Invalid token payload")
        return email
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=400, detail="Verification link has expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=400, detail="Invalid verification token")    