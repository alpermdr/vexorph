import uuid
import bcrypt
from fastapi import APIRouter, HTTPException, Depends
from sqlmodel import Session, select
from app.db.models import User, TokenUsage, get_session
from app.schemas.pydantic_models import LoginRequest, PurchaseRequest
from app.core.security import sanitize_input
from logging_config import logger

router = APIRouter()

TIER_TOKEN_LIMITS = {
    "starter": 1_000_000,
    "plus":    5_000_000,
    "pro":    10_000_000,
}

@router.post("/login")
async def login(request: LoginRequest, session: Session = Depends(get_session)):
    try:
        username = sanitize_input(request.key)
        statement = select(User).where(User.username == username)
        user = session.exec(statement).first()
        
        if user:
            if bcrypt.checkpw(request.key.encode('utf-8'), user.password_hash.encode('utf-8')):
                return {"success": True}
                
        return {"success": False, "message": "Invalid key"}
    except Exception as e:
        logger.error(f"Error in login: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/purchase")
async def purchase_key(request: PurchaseRequest, session: Session = Depends(get_session)):
    tier = request.tier.lower()
    token_limit = TIER_TOKEN_LIMITS.get(tier, 1_000_000)
    
    new_key = "vx-" + str(uuid.uuid4()).replace("-", "")[:12]
    pw_hash = bcrypt.hashpw(new_key.encode('utf-8'), bcrypt.gensalt()).decode("utf-8")
    
    try:
        # Create user
        new_user = User(username=new_key, password_hash=pw_hash)
        session.add(new_user)
        
        # Initialize tokens
        token_entry = session.get(TokenUsage, new_key)
        if not token_entry:
            token_entry = TokenUsage(username=new_key, tokens_used=0, tokens_limit=token_limit)
            session.add(token_entry)
        else:
            token_entry.tokens_limit = token_limit
            session.add(token_entry)
            
        session.commit()
        return {"success": True, "key": new_key, "tier": tier, "token_limit": token_limit}
    except Exception as e:
        session.rollback()
        logger.error(f"Error generating purchase key: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate key")
