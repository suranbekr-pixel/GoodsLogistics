from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List

from mysite.database.models import Category
from mysite.database.schema import CategoryCreateSchema, CategoryOutputSchema, CategoryUpdateSchema
from mysite.api.auth import get_db

category_router = APIRouter(tags=['Category'])


@category_router.get('/', response_model=List[CategoryOutputSchema], summary='Категориялардын тизмеси')
@category_router.get('', response_model=List[CategoryOutputSchema], include_in_schema=False)
async def list_categories(db: Session = Depends(get_db)):
    return db.query(Category).all()


@category_router.post('/', response_model=CategoryOutputSchema, summary='Жаңы категория кошуу')
@category_router.post('', response_model=CategoryOutputSchema, include_in_schema=False)
async def create_category(category_data: CategoryCreateSchema, db: Session = Depends(get_db)):
    existing = db.query(Category).filter(Category.category_name == category_data.category_name).first()
    if existing:
        return existing

    category = Category(category_name=category_data.category_name)
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


@category_router.get('/{category_id}/', response_model=CategoryOutputSchema, summary='Категориянын толук маалыматы')
@category_router.get('/{category_id}', response_model=CategoryOutputSchema, include_in_schema=False)
async def get_category(category_id: int, db: Session = Depends(get_db)):
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Категория табылган жок")
    return category


@category_router.put('/{category_id}/', response_model=CategoryOutputSchema, summary='Категорияны өзгөртүү')
@category_router.put('/{category_id}', response_model=CategoryOutputSchema, include_in_schema=False)
async def update_category(
    category_id: int,
    category_data: CategoryUpdateSchema,
    db: Session = Depends(get_db)
):
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Категория табылган жок")

    category.category_name = category_data.category_name
    db.commit()
    db.refresh(category)
    return category


@category_router.delete('/{category_id}/', response_model=dict, summary='Категорияны өчүрүү')
@category_router.delete('/{category_id}', response_model=dict, include_in_schema=False)
async def delete_category(category_id: int, db: Session = Depends(get_db)):
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Категория табылган жок")

    db.delete(category)
    db.commit()
    return {"message": "Категория ийгиликтүү өчүрүлдү"}
