from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from mysite.database.models import Product, Store
from mysite.database.schema import ProductCreateSchema, ProductOutputSchema, ProductUpdateSchema
from mysite.api.auth import get_db

product_router = APIRouter(tags=['Product'])


@product_router.get('/', response_model=List[ProductOutputSchema], summary='Товарлардын тизмеси')
@product_router.get('', response_model=List[ProductOutputSchema], include_in_schema=False)
async def list_products(
    store_id: Optional[int] = Query(None, description='Дүкөн боюнча фильтр'),
    db: Session = Depends(get_db)
):
    query = db.query(Product)
    if store_id:
        query = query.filter(Product.store_id == store_id)
    return query.all()


@product_router.post('/', response_model=ProductOutputSchema, summary='Жаңы товар кошуу')
@product_router.post('', response_model=ProductOutputSchema, include_in_schema=False)
async def create_product(product_data: ProductCreateSchema, db: Session = Depends(get_db)):
    store = db.query(Store).filter(Store.id == product_data.store_id).first()
    if not store:
        raise HTTPException(status_code=400, detail="Көрсөтүлгөн дүкөн табылган жок")

    product = Product(
        store_id=product_data.store_id,
        product_name=product_data.product_name,
        price=product_data.price,
        description=product_data.description,
        is_original=product_data.is_original if product_data.is_original is not None else True
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@product_router.get('/{product_id}/', response_model=ProductOutputSchema, summary='Товардын деталдуу маалыматы')
@product_router.get('/{product_id}', response_model=ProductOutputSchema, include_in_schema=False)
async def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Товар табылган жок")
    return product


@product_router.put('/{product_id}/', response_model=ProductOutputSchema, summary='Товардын маалыматын өзгөртүү')
@product_router.put('/{product_id}', response_model=ProductOutputSchema, include_in_schema=False)
async def update_product(
    product_id: int,
    product_data: ProductUpdateSchema,
    db: Session = Depends(get_db)
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Товар табылган жок")

    update_dict = product_data.model_dump(exclude_unset=True) if hasattr(product_data, 'model_dump') else product_data.dict(exclude_unset=True)
    if 'store_id' in update_dict and update_dict['store_id']:
        store = db.query(Store).filter(Store.id == update_dict['store_id']).first()
        if not store:
            raise HTTPException(status_code=400, detail="Көрсөтүлгөн дүкөн табылган жок")

    for field, val in update_dict.items():
        setattr(product, field, val)
    db.commit()
    db.refresh(product)
    return product


@product_router.delete('/{product_id}/', response_model=dict, summary='Товарды өчүрүү')
@product_router.delete('/{product_id}', response_model=dict, include_in_schema=False)
async def delete_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Товар табылган жок")

    db.delete(product)
    db.commit()
    return {"message": "Товар ийгиликтүү өчүрүлдү"}
