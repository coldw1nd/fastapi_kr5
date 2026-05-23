from fastapi import Header, HTTPException, Depends
from app.storage import db

def get_current_user(
    x_user_id: str = Header(default=None, alias="X-User-Id"),
    x_user_role: str = Header(default="user", alias="X-User-Role")
):
    if x_user_id is None:
        raise HTTPException(status_code=401, detail="X-User-Id header missing")
    try:
        user_id = int(x_user_id)
    except ValueError:
        raise HTTPException(status_code=401, detail="X-User-Id must be an integer")
    
    return {"id": user_id, "role": x_user_role}

def require_admin(user: dict = Depends(get_current_user)):
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user

def get_storage():
    return db