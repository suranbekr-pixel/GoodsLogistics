from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List

from mysite.database.models import City
from mysite.database.schema import CityCreateSchema, CityOutputSchema, CityUpdateSchema
from mysite.api.auth import get_db

city_router = APIRouter(tags=['City'])


@city_router.get('/', response_model=List[CityOutputSchema], summary='Шаарлардын тизмеси')
@city_router.get('', response_model=List[CityOutputSchema], include_in_schema=False)
async def list_cities(db: Session = Depends(get_db)):
    return db.query(City).all()


@city_router.post('/', response_model=CityOutputSchema, summary='Жаңы шаар кошуу')
@city_router.post('', response_model=CityOutputSchema, include_in_schema=False)
async def create_city(city_data: CityCreateSchema, db: Session = Depends(get_db)):
    existing = db.query(City).filter(City.city_name == city_data.city_name).first()
    if existing:
        return existing

    city = City(city_name=city_data.city_name)
    db.add(city)
    db.commit()
    db.refresh(city)
    return city


@city_router.get('/{city_id}/', response_model=CityOutputSchema, summary='Шаардын деталдуу маалыматы')
@city_router.get('/{city_id}', response_model=CityOutputSchema, include_in_schema=False)
async def get_city(city_id: int, db: Session = Depends(get_db)):
    city = db.query(City).filter(City.id == city_id).first()
    if not city:
        raise HTTPException(status_code=404, detail="Шаар табылган жок")
    return city


@city_router.put('/{city_id}/', response_model=CityOutputSchema, summary='Шаардын атын өзгөртүү')
@city_router.put('/{city_id}', response_model=CityOutputSchema, include_in_schema=False)
async def update_city(
    city_id: int,
    city_data: CityUpdateSchema,
    db: Session = Depends(get_db)
):
    city = db.query(City).filter(City.id == city_id).first()
    if not city:
        raise HTTPException(status_code=404, detail="Шаар табылган жок")

    city.city_name = city_data.city_name
    db.commit()
    db.refresh(city)
    return city


@city_router.delete('/{city_id}/', response_model=dict, summary='Шаарды өчүрүү')
@city_router.delete('/{city_id}', response_model=dict, include_in_schema=False)
async def delete_city(city_id: int, db: Session = Depends(get_db)):
    city = db.query(City).filter(City.id == city_id).first()
    if not city:
        raise HTTPException(status_code=404, detail="Шаар табылган жок")

    db.delete(city)
    db.commit()
    return {"message": "Шаар ийгиликтүү өчүрүлдү"}
