from typing import Optional
from sqlmodel import Field, SQLModel, create_engine, Session
from datetime import datetime

# ── Models ─────────────────────────────────────────────────────────────────────

class User(SQLModel, table=True):
    """Registered users with a credit balance."""
    __tablename__ = "users"
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(index=True, unique=True)
    password_hash: str
    name: str = Field(default="")
    balance: int = Field(default=0)                # Current credit balance
    tokens_used: int = Field(default=0)
    tokens_limit: int = Field(default=0)
    plan: str = Field(default="starter")           # starter | plus | pro
    is_active: bool = Field(default=True)
    is_admin: bool = Field(default=False)
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())


class UserSession(SQLModel, table=True):
    """Simple token-based sessions."""
    __tablename__ = "user_sessions"
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(index=True)
    token: str = Field(index=True, unique=True)
    expires_at: str
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())


class Chat(SQLModel, table=True):
    """Kaydedilmiş sohbet oturumları."""
    __tablename__ = "chats"
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(default="Yeni Sohbet")
    summary: str = Field(default="")
    user_id: Optional[int] = Field(default=None, index=True)  # None = anonim
    session_uuid: str = Field(default="", index=True)        # anonim oturumlar için
    selected_model: str = Field(default="")
    router_logic: str = Field(default="balanced")            # cost_optimized | balanced | quality_optimized
    messages_count: int = Field(default=0)
    is_pinned: bool = Field(default=False)
    is_archived: bool = Field(default=False)
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now().isoformat())


class ChatMessage(SQLModel, table=True):
    """Bir sohbete ait bireysel mesajlar."""
    __tablename__ = "chat_messages"
    id: Optional[int] = Field(default=None, primary_key=True)
    chat_id: int = Field(index=True, foreign_key="chats.id")
    role: str = Field(default="user")                        # user | assistant | system
    content: str = Field(default="")
    warnings: str = Field(default="")
    meta_model: str = Field(default="")                      # cevabı üreten model
    meta_router: str = Field(default="")
    meta_from_cache: bool = Field(default=False)
    meta_usage_json: str = Field(default="{}")               # prompt/completion/total tokens
    is_error: bool = Field(default=False)
    order_index: int = Field(default=0)                      # mesaj sırası
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())


# ── DB Config ───────────────────────────────────────────────────────────

# Use an absolute path or a path relative to the app directory to avoid multiple DBs
import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# In Docker, mounted volume takes precedence. Use /app/data for persistent storage
DB_DIR = os.path.join(os.getenv("DATA_DIR", os.path.join(BASE_DIR, "..", "..", "datas")))
os.makedirs(DB_DIR, exist_ok=True)
sqlite_file_name = os.path.join(DB_DIR, "users.sqlite3")
sqlite_url = f"sqlite:///{sqlite_file_name}"

engine = create_engine(
    sqlite_url,
    echo=False,
    connect_args={"check_same_thread": False},
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True
)

def init_db():
    from sqlalchemy import event
    from sqlalchemy.engine import Engine

    @event.listens_for(Engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA synchronous=NORMAL")
        cursor.execute("PRAGMA busy_timeout=5000")
        cursor.close()

    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session
