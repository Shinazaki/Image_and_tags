import os
import uuid
from datetime import datetime,timedelta,timezone
import jwt
from fastapi import HTTPException
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY_JWT")
ALGORITHM = "HS256"
ACCESS_EXPIRE_MINUTES = os.getenv("ACCESS_EXPIRE_MINUTES")
REFRESH_EXPIRE_DAYS = os.getenv("REFRESH_EXPIRE_DAYS")

def create_access_token(user_id:int) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_EXPIRE_MINUTES)
    payload = {
        "sub" : str(user_id),
        "type": "access",
        "exp" : expire
    }
    return jwt.encode(payload,SECRET_KEY,ALGORITHM)

def create_refresh_token(user_id: int)-> tuple[str,str]:
    jti = str(uuid.uuid4())
    expire = datetime.now(timezone.utc) + timedelta(days=REFRESH_EXPIRE_DAYS)
    payload = {
        "sub": str(user_id),
        "jti": jti,
        "type": "refresh",
        "exp": expire
    }
    token = jwt.encode(payload,SECRET_KEY,ALGORITHM)
    return token,jti

def decode_token(token:str,expected_type: str) -> dict:
    try:
        payload = jwt.decode(token,SECRET_KEY,ALGORITHM)
        if payload["type"] != expected_type:
            raise HTTPException(status_code=401,detail="Invalid token type")
        if not payload.get("sub"):
            raise HTTPException(status_code=401, detail="Invalid token payload")
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")