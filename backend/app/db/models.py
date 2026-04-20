from typing import Optional
from sqlmodel import Field, SQLModel, create_engine, Session
from datetime import datetime

class User(SQLModel, table=True):
    __tablename__ = "users"
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True)
    password_hash: str

class TokenUsage(SQLModel, table=True):
    __tablename__ = "token_usage"
    username: str = Field(primary_key=True)
    tokens_used: int = Field(default=0)
    tokens_limit: int = Field(default=1000000)
    last_reset: str = Field(default_factory=lambda: datetime.now().isoformat())

# DB Config
sqlite_file_name = "users.sqlite3"
sqlite_url = f"sqlite:///{sqlite_file_name}"

engine = create_engine(sqlite_url, echo=False)

def init_db():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session
