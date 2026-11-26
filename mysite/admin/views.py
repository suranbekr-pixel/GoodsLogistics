from sqladmin import ModelView
from mysite.database.models import User, Category, Store, Product, Review, City, Order


class UserAdmin(ModelView, model=User):
    column_list = [User.id, User.username, User.email, User.status, User.is_active, User.created_date]
    column_searchable_list = [User.username, User.email]
    column_filters = [User.status, User.is_active]
    name = "User"
    name_plural = "Users"
    icon = "fa-solid fa-user"


class CategoryAdmin(ModelView, model=Category):
    column_list = [Category.id, Category.category_name]
    column_searchable_list = [Category.category_name]
    name = "Category"
    name_plural = "Categories"
    icon = "fa-solid fa-list"


class StoreAdmin(ModelView, model=Store):
    column_list = [Store.id, Store.store_name, Store.category_id, Store.store_image]
    column_searchable_list = [Store.store_name]
    column_filters = [Store.category_id]
    name = "Store"
    name_plural = "Stores"
    icon = "fa-solid fa-shop"


class ProductAdmin(ModelView, model=Product):
    column_list = [Product.id, Product.product_name, Product.store_id, Product.price, Product.is_original, Product.create_date]
    column_searchable_list = [Product.product_name]
    column_filters = [Product.store_id, Product.is_original]
    name = "Product"
    name_plural = "Products"
    icon = "fa-solid fa-box"


class ReviewAdmin(ModelView, model=Review):
    column_list = [Review.id, Review.store_id, Review.user_id, Review.stars, Review.text, Review.created_date]
    column_filters = [Review.store_id, Review.stars]
    name = "Review"
    name_plural = "Reviews"
    icon = "fa-solid fa-star"


class CityAdmin(ModelView, model=City):
    column_list = [City.id, City.city_name]
    column_searchable_list = [City.city_name]
    name = "City"
    name_plural = "Cities"
    icon = "fa-solid fa-city"


class OrderAdmin(ModelView, model=Order):
    column_list = [Order.id, Order.product_id, Order.user_id, Order.city_id, Order.quantity, Order.total_price, Order.created_date]
    column_filters = [Order.city_id, Order.user_id]
    name = "Order"
    name_plural = "Orders"
    icon = "fa-solid fa-truck"
