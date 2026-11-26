from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from mysite.database.models import Order, Product, User, City
from mysite.database.schema import OrderCreateSchema, OrderOutputSchema, OrderUpdateSchema
from mysite.api.auth import get_db

order_router = APIRouter(tags=['Order'])


@order_router.get('/', response_model=List[OrderOutputSchema], summary='Бардык буйрутмалардын тизмеси')
@order_router.get('', response_model=List[OrderOutputSchema], include_in_schema=False)
async def list_orders(
    user_id: Optional[int] = Query(None, description='Колдонуучу боюнча фильтр'),
    city_id: Optional[int] = Query(None, description='Шаар боюнча фильтр'),
    db: Session = Depends(get_db)
):
    query = db.query(Order)
    if user_id:
        query = query.filter(Order.user_id == user_id)
    if city_id:
        query = query.filter(Order.city_id == city_id)
    return query.all()


@order_router.post('/', response_model=OrderOutputSchema, summary='Жаңы заказ түзүү')
@order_router.post('', response_model=OrderOutputSchema, include_in_schema=False)
async def create_order(order_data: OrderCreateSchema, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == order_data.product_id).first()
    if not product:
        raise HTTPException(status_code=400, detail="Көрсөтүлгөн товар табылган жок")

    user = db.query(User).filter(User.id == order_data.user_id).first()
    if not user:
        raise HTTPException(status_code=400, detail="Көрсөтүлгөн колдонуучу табылган жок")

    city = db.query(City).filter(City.id == order_data.city_id).first()
    if not city:
        raise HTTPException(status_code=400, detail="Көрсөтүлгөн шаар табылган жок")

    quantity = order_data.quantity if (order_data.quantity and order_data.quantity > 0) else 1
    total_price = order_data.total_price if order_data.total_price is not None else (product.price * quantity)

    order = Order(
        product_id=order_data.product_id,
        user_id=order_data.user_id,
        city_id=order_data.city_id,
        quantity=quantity,
        total_price=total_price
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


@order_router.get('/{order_id}/', response_model=OrderOutputSchema, summary='Заказдын толук маалыматы')
@order_router.get('/{order_id}', response_model=OrderOutputSchema, include_in_schema=False)
async def get_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Заказ табылган жок")
    return order


@order_router.put('/{order_id}/', response_model=OrderOutputSchema, summary='Заказды өзгөртүү')
@order_router.put('/{order_id}', response_model=OrderOutputSchema, include_in_schema=False)
async def update_order(
    order_id: int,
    order_data: OrderUpdateSchema,
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Заказ табылган жок")

    update_dict = order_data.model_dump(exclude_unset=True) if hasattr(order_data, 'model_dump') else order_data.dict(exclude_unset=True)

    if 'product_id' in update_dict and update_dict['product_id']:
        product = db.query(Product).filter(Product.id == update_dict['product_id']).first()
        if not product:
            raise HTTPException(status_code=400, detail="Көрсөтүлгөн товар табылган жок")

    if 'user_id' in update_dict and update_dict['user_id']:
        user = db.query(User).filter(User.id == update_dict['user_id']).first()
        if not user:
            raise HTTPException(status_code=400, detail="Көрсөтүлгөн колдонуучу табылган жок")

    if 'city_id' in update_dict and update_dict['city_id']:
        city = db.query(City).filter(City.id == update_dict['city_id']).first()
        if not city:
            raise HTTPException(status_code=400, detail="Көрсөтүлгөн шаар табылган жок")

    for field, val in update_dict.items():
        setattr(order, field, val)

    # Re-calculate total price if quantity changed and total_price wasn't explicitly passed
    if 'quantity' in update_dict and 'total_price' not in update_dict:
        product = db.query(Product).filter(Product.id == order.product_id).first()
        if product:
            order.total_price = product.price * order.quantity

    db.commit()
    db.refresh(order)
    return order


@order_router.delete('/{order_id}/', response_model=dict, summary='Заказды өчүрүү')
@order_router.delete('/{order_id}', response_model=dict, include_in_schema=False)
async def delete_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Заказ табылган жок")

    db.delete(order)
    db.commit()
    return {"message": "Заказ ийгиликтүү өчүрүлдү"}
