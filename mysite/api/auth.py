from fastapi import APIRouter, HTTPException, Depends, Header, Body
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer
from datetime import timedelta, datetime
from typing import Optional
from jose import jwt, JWTError

from mysite.database.models import User, RefreshToken, UserStatusChoices
from mysite.database.schema import (
    UserRegisterSchema,
    UserLoginSchema,
    UserOutputSchema
)
from mysite.database.db import SessionLocal
from mysite.config import (
    SECRET_KEY, ALGORITHM,
    ACCESS_TOKEN_LIFETIME_DAYS, REFRESH_TOKEN_LIFETIME_DAYS
)

pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')
oauth2_schema = OAuth2PasswordBearer(tokenUrl='/auth/login/')

auth_router = APIRouter(prefix='/auth', tags=['Authorization'])


async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


credentials_exception = HTTPException(
    status_code=401,
    detail='Access token туура эмес же мөөнөтү бүттү',
    headers={'WWW-Authenticate': 'Bearer'},
)


async def get_current_user(token: str = Depends(oauth2_schema), db: Session = Depends(get_db)) -> User:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        subject = payload.get('sub')
        if subject is None:
            raise credentials_exception
        user_id = int(subject)
    except (JWTError, ValueError, TypeError):
        raise credentials_exception

    user_db = db.query(User).filter(User.id == user_id).first()
    if not user_db:
        raise credentials_exception

    return user_db


async def get_optional_current_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
) -> Optional[User]:
    if not authorization:
        return None
    try:
        parts = authorization.strip().split()
        if len(parts) != 2 or parts[0].lower() != 'bearer':
            return None
        token = parts[1]
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        subject = payload.get('sub')
        if subject is None:
            return None
        user_id = int(subject)
        return db.query(User).filter(User.id == user_id).first()
    except Exception:
        return None


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    expires = datetime.utcnow() + (expires_delta if expires_delta else timedelta(days=ACCESS_TOKEN_LIFETIME_DAYS))
    to_encode.update({'exp': expires})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def create_refresh_token(data: dict):
    return create_access_token(data, expires_delta=timedelta(days=REFRESH_TOKEN_LIFETIME_DAYS))


def get_token_data(user: User):
    return {
        'sub': str(user.id),
        'username': user.username,
        'email': user.email,
        'status': user.status.value if hasattr(user.status, 'value') else str(user.status)
    }


@auth_router.post('/register/', response_model=dict, summary='Колдонуучуну каттоо')
@auth_router.post('/register', response_model=dict, include_in_schema=False)
async def register(user: UserRegisterSchema, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(
        (User.username == user.username) | (User.email == user.email)
    ).first()
    if existing_user:
        raise HTTPException(status_code=400, detail='Бул username же email мурда катталган')

    hash_password = get_password_hash(user.password)
    new_user = User(
        username=user.username,
        email=user.email,
        password=hash_password,
        status=user.status
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    token_data = get_token_data(new_user)
    refresh_token = create_refresh_token(token_data)
    token_db = RefreshToken(user_id=new_user.id, token=refresh_token)
    db.add(token_db)
    db.commit()

    return {
        'message': 'Регистрация ийгиликтүү болду'
    }


@auth_router.post('/login/', response_model=dict, summary='Системага кирүү (JWT токен алуу)')
@auth_router.post('/login', response_model=dict, include_in_schema=False)
async def login(user: UserLoginSchema, db: Session = Depends(get_db)):
    user_db = db.query(User).filter(User.username == user.username).first()
    if not user_db or not verify_password(user.password, user_db.password):
        raise HTTPException(status_code=401, detail='Сиз жазган маалымат туура эмес')

    token_data = get_token_data(user_db)
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)

    token_db = RefreshToken(user_id=user_db.id, token=refresh_token)
    db.add(token_db)
    db.commit()

    return {
        'access_token': access_token,
        'refresh_token': refresh_token,
        'token_type': 'Bearer'
    }


@auth_router.post('/refresh/', response_model=dict, summary='Access токенди жаңыртуу')
@auth_router.post('/refresh', response_model=dict, include_in_schema=False)
async def refresh_token_endpoint(
    refresh_token: str = Body(..., embed=True),
    db: Session = Depends(get_db)
):
    try:
        payload = jwt.decode(refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(payload.get('sub'))
    except Exception:
        raise HTTPException(status_code=401, detail='Refresh токен туура эмес же мөөнөтү бүттү')

    token_db = db.query(RefreshToken).filter(
        RefreshToken.user_id == user_id,
        RefreshToken.token == refresh_token
    ).first()
    if not token_db:
        raise HTTPException(status_code=401, detail='Refresh токен базадан табылган жок')

    user_db = db.query(User).filter(User.id == user_id).first()
    if not user_db:
        raise HTTPException(status_code=404, detail='Колдонуучу табылган жок')

    token_data = get_token_data(user_db)
    new_access_token = create_access_token(token_data)
    new_refresh_token = create_refresh_token(token_data)

    token_db.token = new_refresh_token
    token_db.created_date = datetime.utcnow()
    db.commit()

    return {
        'access_token': new_access_token,
        'refresh_token': new_refresh_token,
        'token_type': 'Bearer'
    }


@auth_router.post('/logout/', response_model=dict, summary='Системадан чыгуу')
@auth_router.post('/logout', response_model=dict, include_in_schema=False)
async def logout(
    refresh_token: Optional[str] = Body(None, embed=True),
    current_user: Optional[User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db)
):
    if refresh_token:
        db.query(RefreshToken).filter(RefreshToken.token == refresh_token).delete()
        db.commit()
    elif current_user:
        db.query(RefreshToken).filter(RefreshToken.user_id == current_user.id).delete()
        db.commit()

    return {'message': 'Ийгиликтүү чыктыңыз'}
