"""
auth_service.py
─────────────────
Core logic for user balance system, authentication, and sessions.
"""
import re
import secrets
import bcrypt
from datetime import datetime, timedelta
from sqlmodel import Session, select
from app.db.models import User, UserSession

SESSION_DURATION_DAYS = 30
MAX_ACTIVE_SESSIONS = 5

# ── Password helpers ───────────────────────────────────────────────────────────

def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()

def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())

def is_strong_password(password: str) -> bool:
    return len(password) >= 8 and re.search(r"[A-Za-z]", password) and re.search(r"\d", password)

def normalize_email(email: str) -> str:
    return email.strip().lower()

def normalize_name(name: str) -> str:
    return " ".join(name.strip().split())

def serialize_user(user: User) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "name": user.name,
        "balance": user.balance,
        "tokens_used": user.tokens_used,
        "tokens_limit": user.tokens_limit,
        "plan": user.plan,
        "is_admin": user.is_admin,
    }

# ── Session helpers ────────────────────────────────────────────────────────────

def create_session(db: Session, user_id: int) -> str:
    token = secrets.token_urlsafe(48)
    now = datetime.utcnow()
    expires = (now + timedelta(days=SESSION_DURATION_DAYS)).isoformat()
    existing_sessions = db.exec(
        select(UserSession)
        .where(UserSession.user_id == user_id)
        .order_by(UserSession.created_at.desc())
    ).all()

    for sess in existing_sessions[MAX_ACTIVE_SESSIONS - 1:]:
        db.delete(sess)

    sess = UserSession(user_id=user_id, token=token, expires_at=expires)
    db.add(sess)
    db.commit()
    return token

def resolve_session(db: Session, token: str) -> User | None:
    if not token:
        return None
    sess = db.exec(select(UserSession).where(UserSession.token == token)).first()
    if not sess:
        return None
    if datetime.utcnow() > datetime.fromisoformat(sess.expires_at):
        db.delete(sess)
        db.commit()
        return None
    return db.get(User, sess.user_id)

def delete_session(db: Session, token: str) -> None:
    sess = db.exec(select(UserSession).where(UserSession.token == token)).first()
    if sess:
        db.delete(sess)
        db.commit()

# ── User management ────────────────────────────────────────────────────────────

def get_user_by_email(db: Session, email: str) -> User | None:
    return db.exec(select(User).where(User.email == normalize_email(email))).first()

def register_user(db: Session, email: str, password: str, name: str) -> User:
    user = User(
        email=normalize_email(email),
        password_hash=hash_password(password),
        name=normalize_name(name),
        balance=0,         # Zero initial balance
        tokens_used=0,
        tokens_limit=0,
        plan="starter"
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def authenticate_user(db: Session, email: str, password: str) -> User | None:
    user = get_user_by_email(db, email)
    if user and verify_password(password, user.password_hash) and user.is_active:
        return user
    return None

def add_credits(db: Session, user: User, amount: int) -> User:
    user.balance += amount
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def deduct_credits(db: Session, user: User, amount: int) -> bool:
    """Returns True if successful, False if insufficient balance."""
    if user.balance < amount:
        return False
    user.balance -= amount
    db.add(user)
    db.commit()
    db.refresh(user)
    return True
