"""
Seguridad: JWT y hashing de contraseñas

USAR CUANDO HAGAS EL MÓDULO DE USERS

Ejemplo en users/service.py:
    from app.core.security import get_password_hash, verify_password
    
    def create_user(self, data):
        hashed_password = get_password_hash(data.password)
        user = User(email=data.email, hashed_password=hashed_password)
        return self.repository.create(user)
"""

from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_PREFIX}/auth/login")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica contraseña contra hash"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Genera hash de contraseña"""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Crea token JWT
    
    Ejemplo:
        token = create_access_token({"sub": user.email})
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def verify_token(token: str) -> dict:
    """Verifica y decodifica token JWT"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_user(token: str = Depends(oauth2_scheme)):
    """
    Dependencia para proteger endpoints
    
    Uso:
        @router.get('/protected')
        def protected_route(current_user = Depends(get_current_user)):
            return {"user": current_user}
    """
    payload = verify_token(token)
    user_email: str = payload.get("sub")
    if user_email is None:
        raise HTTPException(status_code=401, detail="Token inválido")
    
    # TODO: Obtener usuario de DB cuando hagas el módulo users
    return {"email": user_email}