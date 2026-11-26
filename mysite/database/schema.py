from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from .models import UserStatusChoices


# ---------------- USER SCHEMAS ---------------- #
class UserRegisterSchema(BaseModel):
    username: str
    email: str
    password: str
    status: UserStatusChoices = UserStatusChoices.buyer


class UserLoginSchema(BaseModel):
    username: str
    password: str


class UserOutputSchema(BaseModel):
    id: int
    username: str
    email: str
    password: str
    status: UserStatusChoices
    created_date: datetime

    class Config:
        from_attributes = True


class UserUpdateSchema(BaseModel):
    username: Optional[str] = None
    email: Optional[str] = None
    password: Optional[str] = None
    status: Optional[UserStatusChoices] = None


# ---------------- CATEGORY SCHEMAS ---------------- #
class CategoryCreateSchema(BaseModel):
    category_name: str


class CategoryOutputSchema(BaseModel):
    id: int
    category_name: str

    class Config:
        from_attributes = True


class CategoryUpdateSchema(BaseModel):
    category_name: str


# ---------------- CITY SCHEMAS ---------------- #
class CityCreateSchema(BaseModel):
    city_name: str


class CityOutputSchema(BaseModel):
    id: int
    city_name: str

    class Config:
        from_attributes = True


class CityUpdateSchema(BaseModel):
    city_name: str


# ---------------- STORE SCHEMAS ---------------- #
class StoreCreateSchema(BaseModel):
    store_name: str
    category_id: int
    store_image: Optional[str] = None


class StoreOutputSchema(BaseModel):
    id: int
    store_name: str
    category_id: int
    store_image: Optional[str] = None

    class Config:
        from_attributes = True


class StoreUpdateSchema(BaseModel):
    store_name: Optional[str] = None
    category_id: Optional[int] = None
    store_image: Optional[str] = None


# ---------------- PRODUCT SCHEMAS ---------------- #
class ProductCreateSchema(BaseModel):
    store_id: int
    product_name: str
    price: float
    description: Optional[str] = None
    is_original: Optional[bool] = True


class ProductOutputSchema(BaseModel):
    id: int
    store_id: int
    product_name: str
    price: float
    description: Optional[str] = None
    is_original: bool
    create_date: datetime

    class Config:
        from_attributes = True


class ProductUpdateSchema(BaseModel):
    store_id: Optional[int] = None
    product_name: Optional[str] = None
    price: Optional[float] = None
    description: Optional[str] = None
    is_original: Optional[bool] = None


# ---------------- REVIEW SCHEMAS ---------------- #
class ReviewCreateSchema(BaseModel):
    store_id: int
    user_id: int
    text: str
    stars: int = Field(..., ge=1, le=5)


class ReviewOutputSchema(BaseModel):
    id: int
    store_id: int
    user_id: int
    text: str
    stars: int
    created_date: datetime

    class Config:
        from_attributes = True


class ReviewUpdateSchema(BaseModel):
    store_id: Optional[int] = None
    user_id: Optional[int] = None
    text: Optional[str] = None
    stars: Optional[int] = Field(None, ge=1, le=5)


# ---------------- ORDER SCHEMAS ---------------- #
class OrderCreateSchema(BaseModel):
    product_id: int
    user_id: int
    city_id: int
    quantity: Optional[int] = 1
    total_price: Optional[float] = None


class OrderOutputSchema(BaseModel):
    id: int
    product_id: int
    user_id: int
    city_id: int
    quantity: int
    total_price: float
    created_date: datetime

    class Config:
        from_attributes = True


class OrderUpdateSchema(BaseModel):
    product_id: Optional[int] = None
    user_id: Optional[int] = None
    city_id: Optional[int] = None
    quantity: Optional[int] = None
    total_price: Optional[float] = None
