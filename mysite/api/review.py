from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from mysite.database.models import Review, Store, User
from mysite.database.schema import ReviewCreateSchema, ReviewOutputSchema, ReviewUpdateSchema
from mysite.api.auth import get_db

review_router = APIRouter(tags=['Review'])


@review_router.get('/', response_model=List[ReviewOutputSchema], summary='Пикирлердин тизмеси')
@review_router.get('', response_model=List[ReviewOutputSchema], include_in_schema=False)
async def list_reviews(
    store_id: Optional[int] = Query(None, description='Дүкөн боюнча фильтр'),
    user_id: Optional[int] = Query(None, description='Колдонуучу боюнча фильтр'),
    db: Session = Depends(get_db)
):
    query = db.query(Review)
    if store_id:
        query = query.filter(Review.store_id == store_id)
    if user_id:
        query = query.filter(Review.user_id == user_id)
    return query.all()


@review_router.post('/', response_model=ReviewOutputSchema, summary='Дүкөнгө пикир жана баа калтыруу')
@review_router.post('', response_model=ReviewOutputSchema, include_in_schema=False)
async def create_review(review_data: ReviewCreateSchema, db: Session = Depends(get_db)):
    store = db.query(Store).filter(Store.id == review_data.store_id).first()
    if not store:
        raise HTTPException(status_code=400, detail="Көрсөтүлгөн дүкөн табылган жок")

    user = db.query(User).filter(User.id == review_data.user_id).first()
    if not user:
        raise HTTPException(status_code=400, detail="Көрсөтүлгөн колдонуучу табылган жок")

    review = Review(
        store_id=review_data.store_id,
        user_id=review_data.user_id,
        text=review_data.text,
        stars=review_data.stars
    )
    db.add(review)
    db.commit()
    db.refresh(review)
    return review


@review_router.get('/{review_id}/', response_model=ReviewOutputSchema, summary='Пикирдин толук маалыматы')
@review_router.get('/{review_id}', response_model=ReviewOutputSchema, include_in_schema=False)
async def get_review(review_id: int, db: Session = Depends(get_db)):
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Пикир табылган жок")
    return review


@review_router.put('/{review_id}/', response_model=ReviewOutputSchema, summary='Пикирди өзгөртүү')
@review_router.put('/{review_id}', response_model=ReviewOutputSchema, include_in_schema=False)
async def update_review(
    review_id: int,
    review_data: ReviewUpdateSchema,
    db: Session = Depends(get_db)
):
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Пикир табылган жок")

    update_dict = review_data.model_dump(exclude_unset=True) if hasattr(review_data, 'model_dump') else review_data.dict(exclude_unset=True)
    if 'store_id' in update_dict and update_dict['store_id']:
        store = db.query(Store).filter(Store.id == update_dict['store_id']).first()
        if not store:
            raise HTTPException(status_code=400, detail="Көрсөтүлгөн дүкөн табылган жок")

    if 'user_id' in update_dict and update_dict['user_id']:
        user = db.query(User).filter(User.id == update_dict['user_id']).first()
        if not user:
            raise HTTPException(status_code=400, detail="Көрсөтүлгөн колдонуучу табылган жок")

    for field, val in update_dict.items():
        setattr(review, field, val)
    db.commit()
    db.refresh(review)
    return review


@review_router.delete('/{review_id}/', response_model=dict, summary='Пикирди өчүрүү')
@review_router.delete('/{review_id}', response_model=dict, include_in_schema=False)
async def delete_review(review_id: int, db: Session = Depends(get_db)):
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Пикир табылган жок")

    db.delete(review)
    db.commit()
    return {"message": "Пикир ийгиликтүү өчүрүлдү"}
