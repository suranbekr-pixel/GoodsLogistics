from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List, Optional

from mysite.database.models import User
from mysite.database.schema import (
    UserOutputSchema,
    UserRegisterSchema,
    UserLoginSchema,
    UserUpdateSchema
)
from mysite.api.auth import get_db, get_password_hash, register, login

user_router = APIRouter(tags=['User'])


@user_router.get('/', response_model=List[UserOutputSchema], summary='Колдонуучулардын тизмеси')
@user_router.get('', response_model=List[UserOutputSchema], include_in_schema=False)
async def list_users(db: Session = Depends(get_db)):
    return db.query(User).all()


@user_router.post('/', response_model=UserOutputSchema, summary='Жаңы колдонуучу түзүү')
@user_router.post('', response_model=UserOutputSchema, include_in_schema=False)
async def create_user_direct(user_data: UserRegisterSchema, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(
        (User.username == user_data.username) | (User.email == user_data.email)
    ).first()
    if existing_user:
        return existing_user

    hash_password = get_password_hash(user_data.password)
    new_user = User(
        username=user_data.username,
        email=user_data.email,
        password=hash_password,
        status=user_data.status
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@user_router.get('/{user_id}/', response_model=UserOutputSchema, summary='Колдонуучунун деталдуу маалыматы')
@user_router.get('/{user_id}', response_model=UserOutputSchema, include_in_schema=False)
async def get_user_by_id(user_id: int, db: Session = Depends(get_db)):
    user_db = db.query(User).filter(User.id == user_id).first()
    if not user_db:
        raise HTTPException(status_code=404, detail="Колдонуучу табылган жок")
    return user_db


@user_router.put('/{user_id}/', response_model=dict, summary='Колдонуучунун маалыматын өзгөртүү')
@user_router.put('/{user_id}', response_model=dict, include_in_schema=False)
async def update_user(user_id: int, user_data: UserUpdateSchema, db: Session = Depends(get_db)):
    user_db = db.query(User).filter(User.id == user_id).first()
    if not user_db:
        raise HTTPException(status_code=404, detail="Колдонуучу табылган жок")

    update_dict = user_data.model_dump(exclude_unset=True) if hasattr(user_data, 'model_dump') else user_data.dict(exclude_unset=True)
    if 'password' in update_dict and update_dict['password']:
        update_dict['password'] = get_password_hash(update_dict['password'])

    for field, val in update_dict.items():
        setattr(user_db, field, val)
    db.commit()
    db.refresh(user_db)
    return {
        "message": "updated",
        "user": {
            "id": user_db.id,
            "username": user_db.username,
            "email": user_db.email,
            "status": user_db.status.value if hasattr(user_db.status, 'value') else str(user_db.status)
        }
    }


@user_router.delete('/{user_id}/', response_model=dict, summary='Колдонуучуну өчүрүү')
@user_router.delete('/{user_id}', response_model=dict, include_in_schema=False)
async def delete_user(user_id: int, db: Session = Depends(get_db)):
    user_db = db.query(User).filter(User.id == user_id).first()
    if not user_db:
        raise HTTPException(status_code=404, detail="Колдонуучу табылган жок")
    db.delete(user_db)
    db.commit()
    return {"message": "Колдонуучу ийгиликтүү өчүрүлдү"}


@user_router.post('/register/', response_model=dict, include_in_schema=False)
@user_router.post('/register', response_model=dict, include_in_schema=False)
async def user_register_alias(user_data: UserRegisterSchema, db: Session = Depends(get_db)):
    return await register(user=user_data, db=db)


@user_router.post('/login/', response_model=dict, include_in_schema=False)
@user_router.post('/login', response_model=dict, include_in_schema=False)
async def user_login_alias(user_data: UserLoginSchema, db: Session = Depends(get_db)):
    return await login(user=user_data, db=db)
