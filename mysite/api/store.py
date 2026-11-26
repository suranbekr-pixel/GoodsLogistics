from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from mysite.database.models import Store, Category
from mysite.database.schema import StoreCreateSchema, StoreOutputSchema, StoreUpdateSchema
from mysite.api.auth import get_db

store_router = APIRouter(tags=['Store'])


@store_router.get('/', response_model=List[StoreOutputSchema], summary='Бардык дүкөндөрдүн тизмеси')
@store_router.get('', response_model=List[StoreOutputSchema], include_in_schema=False)
async def list_stores(
    category_id: Optional[int] = Query(None, description='Категория боюнча фильтр'),
    db: Session = Depends(get_db)
):
    query = db.query(Store)
    if category_id:
        query = query.filter(Store.category_id == category_id)
    return query.all()


@store_router.post('/', response_model=StoreOutputSchema, summary='Жаңы дүкөн кошуу')
@store_router.post('', response_model=StoreOutputSchema, include_in_schema=False)
async def create_store(store_data: StoreCreateSchema, db: Session = Depends(get_db)):
    category = db.query(Category).filter(Category.id == store_data.category_id).first()
    if not category:
        raise HTTPException(status_code=400, detail="Көрсөтүлгөн категория табылган жок")

    store = Store(
        store_name=store_data.store_name,
        category_id=store_data.category_id,
        store_image=store_data.store_image
    )
    db.add(store)
    db.commit()
    db.refresh(store)
    return store


@store_router.get('/{store_id}/', response_model=StoreOutputSchema, summary='Дүкөндүн деталдуу маалыматы')
@store_router.get('/{store_id}', response_model=StoreOutputSchema, include_in_schema=False)
async def get_store(store_id: int, db: Session = Depends(get_db)):
    store = db.query(Store).filter(Store.id == store_id).first()
    if not store:
        raise HTTPException(status_code=404, detail="Дүкөн табылган жок")
    return store


@store_router.put('/{store_id}/', response_model=StoreOutputSchema, summary='Дүкөндүн маалыматын өзгөртүү')
@store_router.put('/{store_id}', response_model=StoreOutputSchema, include_in_schema=False)
async def update_store(
    store_id: int,
    store_data: StoreUpdateSchema,
    db: Session = Depends(get_db)
):
    store = db.query(Store).filter(Store.id == store_id).first()
    if not store:
        raise HTTPException(status_code=404, detail="Дүкөн табылган жок")

    update_dict = store_data.model_dump(exclude_unset=True) if hasattr(store_data, 'model_dump') else store_data.dict(exclude_unset=True)
    if 'category_id' in update_dict and update_dict['category_id']:
        category = db.query(Category).filter(Category.id == update_dict['category_id']).first()
        if not category:
            raise HTTPException(status_code=400, detail="Көрсөтүлгөн категория табылган жок")

    for field, val in update_dict.items():
        setattr(store, field, val)
    db.commit()
    db.refresh(store)
    return store


@store_router.delete('/{store_id}/', response_model=dict, summary='Дүкөндү өчүрүү')
@store_router.delete('/{store_id}', response_model=dict, include_in_schema=False)
async def delete_store(store_id: int, db: Session = Depends(get_db)):
    store = db.query(Store).filter(Store.id == store_id).first()
    if not store:
        raise HTTPException(status_code=404, detail="Дүкөн табылган жок")

    db.delete(store)
    db.commit()
    return {"message": "Дүкөн ийгиликтүү өчүрүлдү"}
