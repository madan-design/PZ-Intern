import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from backend.config import JWT_SECRET
from backend.database import fetch_one

security = HTTPBearer()


def verify_user(email: str, password: str):
    """
    For dev: password is stored in users.password_hash as plain text.
    If you later switch to bcrypt, you can update this.
    """
    row = fetch_one(
        "SELECT user_id, password_hash, full_name, building_id FROM users WHERE user_id = %s",
        (email,),
    )
    if not row:
        return None

    stored_pw = row[1]
    if stored_pw != password:
        return None

    return {
        "email": row[0],
        "full_name": row[2],
        "building": row[3],
    }


def create_access_token(user: dict) -> str:
    payload = {
        "sub": user["email"],
        "building": user["building"],
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")
    return token


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> dict:
    token = credentials.credentials
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        email = payload.get("sub")
        building = payload.get("building")
        if not email or not building:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
            )
        return {"email": email, "building": building}
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )
