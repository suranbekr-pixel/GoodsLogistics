from .db import Base
from sqlalchemy import String, Integer, Float, ForeignKey, DateTime, Boolean, Text, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from typing import Optional, List
from enum import Enum as PyEnum


class UserStatusChoices(str, PyEnum):
    buyer = "buyer"
    seller = "seller"
    manager = "manager"
    courier = "courier"


class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    password: Mapped[str] = mapped_column(String(255))
    status: Mapped[UserStatusChoices] = mapped_column(Enum(UserStatusChoices), default=UserStatusChoices.buyer)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user_tokens: Mapped[List['RefreshToken']] = relationship('RefreshToken', back_populates='token_user', cascade='all, delete-orphan')
    reviews: Mapped[List['Review']] = relationship('Review', back_populates='user', cascade='all, delete-orphan')
    orders: Mapped[List['Order']] = relationship('Order', back_populates='user', cascade='all, delete-orphan')

    def __repr__(self):
        return f"<User {self.username} ({self.status})>"


class RefreshToken(Base):
    __tablename__ = 'refresh_token'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    token: Mapped[str] = mapped_column(String, index=True)
    created_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    token_user: Mapped['User'] = relationship('User', back_populates='user_tokens')


class Category(Base):
    __tablename__ = 'category'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    category_name: Mapped[str] = mapped_column(String(100), unique=True, index=True)

    stores: Mapped[List['Store']] = relationship('Store', back_populates='category', cascade='all, delete-orphan')

    def __repr__(self):
        return f"<Category {self.category_name}>"


class Store(Base):
    __tablename__ = 'store'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    store_name: Mapped[str] = mapped_column(String(120), index=True)
    category_id: Mapped[int] = mapped_column(ForeignKey('category.id'))
    store_image: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    category: Mapped['Category'] = relationship('Category', back_populates='stores')
    products: Mapped[List['Product']] = relationship('Product', back_populates='store', cascade='all, delete-orphan')
    reviews: Mapped[List['Review']] = relationship('Review', back_populates='store', cascade='all, delete-orphan')

    def __repr__(self):
        return f"<Store {self.store_name}>"


class Product(Base):
    __tablename__ = 'product'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    store_id: Mapped[int] = mapped_column(ForeignKey('store.id'))
    product_name: Mapped[str] = mapped_column(String(150), index=True)
    price: Mapped[float] = mapped_column(Float)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_original: Mapped[bool] = mapped_column(Boolean, default=True)
    create_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    store: Mapped['Store'] = relationship('Store', back_populates='products')
    orders: Mapped[List['Order']] = relationship('Order', back_populates='product', cascade='all, delete-orphan')

    def __repr__(self):
        return f"<Product {self.product_name} - {self.price}>"


class Review(Base):
    __tablename__ = 'review'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    store_id: Mapped[int] = mapped_column(ForeignKey('store.id'))
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    text: Mapped[str] = mapped_column(Text)
    stars: Mapped[int] = mapped_column(Integer)  # 1 to 5
    created_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    store: Mapped['Store'] = relationship('Store', back_populates='reviews')
    user: Mapped['User'] = relationship('User', back_populates='reviews')

    def __repr__(self):
        return f"<Review Store={self.store_id} Stars={self.stars}>"


class City(Base):
    __tablename__ = 'city'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    city_name: Mapped[str] = mapped_column(String(100), unique=True, index=True)

    orders: Mapped[List['Order']] = relationship('Order', back_populates='city', cascade='all, delete-orphan')

    def __repr__(self):
        return f"<City {self.city_name}>"


class Order(Base):
    __tablename__ = 'order'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(ForeignKey('product.id'))
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    city_id: Mapped[int] = mapped_column(ForeignKey('city.id'))
    quantity: Mapped[int] = mapped_column(Integer, default=1)
    total_price: Mapped[float] = mapped_column(Float)
    created_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    product: Mapped['Product'] = relationship('Product', back_populates='orders')
    user: Mapped['User'] = relationship('User', back_populates='orders')
    city: Mapped['City'] = relationship('City', back_populates='orders')

    def __repr__(self):
        return f"<Order #{self.id} Product={self.product_id} Qty={self.quantity} Total={self.total_price}>"
