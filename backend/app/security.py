import base64, hashlib, hmac, json, secrets, time
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.config import settings
from app.database import get_db
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 310_000)
    return base64.urlsafe_b64encode(salt + digest).decode()

def verify_password(password: str, stored: str) -> bool:
    try:
        raw = base64.urlsafe_b64decode(stored.encode())
        expected = hashlib.pbkdf2_hmac("sha256", password.encode(), raw[:16], 310_000)
        return hmac.compare_digest(raw[16:], expected)
    except (ValueError, TypeError):
        return False

def create_access_token(user_id: int) -> str:
    enc = lambda value: base64.urlsafe_b64encode(value).rstrip(b"=").decode()
    header = enc(b'{"alg":"HS256","typ":"JWT"}')
    payload = enc(json.dumps({"sub": str(user_id), "exp": int(time.time()) + settings.access_token_minutes * 60}).encode())
    body = f"{header}.{payload}"
    signature = enc(hmac.new(settings.jwt_secret.encode(), body.encode(), hashlib.sha256).digest())
    return f"{body}.{signature}"

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    unauthorized = HTTPException(status_code=401, detail="Invalid or expired authentication token", headers={"WWW-Authenticate": "Bearer"})
    try:
        header, payload, signature = token.split(".")
        body = f"{header}.{payload}"
        expected = base64.urlsafe_b64encode(hmac.new(settings.jwt_secret.encode(), body.encode(), hashlib.sha256).digest()).rstrip(b"=").decode()
        if not hmac.compare_digest(expected, signature): raise unauthorized
        data = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
        if int(data["exp"]) < time.time(): raise unauthorized
        user_id = int(data["sub"])
    except Exception:
        raise unauthorized
    user = db.scalar(select(User).where(User.id == user_id))
    if not user: raise unauthorized
    return user
