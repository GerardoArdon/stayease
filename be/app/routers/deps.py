from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from jose import JWTError
from ..database import get_db
from ..services import auth_service
from ..repositories import user_repo

bearer_scheme = HTTPBearer()

def get_current_user(creds: HTTPAuthorizationCredentials = Depends(bearer_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        token_data = auth_service.decode_token(creds.credentials)
    except JWTError:
        raise credentials_exception
        
    user = user_repo.get_by_id(db, user_id=token_data.user_id)
    if user is None:
        raise credentials_exception
    return user