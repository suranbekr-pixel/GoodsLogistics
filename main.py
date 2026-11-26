from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from mysite.database.db import engine, Base
from mysite.api.auth import auth_router
from mysite.api.user import user_router
from mysite.api.category import category_router
from mysite.api.city import city_router
from mysite.api.store import store_router
from mysite.api.product import product_router
from mysite.api.review import review_router
from mysite.api.order import order_router
from mysite.admin.setup import setup_admin

# 1. Таблицаларды автоматтык түрдө түзүү
Base.metadata.create_all(bind=engine)

openapi_tags = [
    {'name': 'Authorization', 'description': 'JWT аутентификация жана каттоо'},
    {'name': 'User', 'description': 'Колдонуучуларды башкаруу (CRUD)'},
    {'name': 'Category', 'description': 'Товар категориялары (CRUD)'},
    {'name': 'City', 'description': 'Шаарлар (CRUD)'},
    {'name': 'Store', 'description': 'Дүкөндөр (CRUD)'},
    {'name': 'Product', 'description': 'Товарлар (CRUD)'},
    {'name': 'Review', 'description': 'Пикирлер жана рейтинг (CRUD)'},
    {'name': 'Order', 'description': 'Буйрутмалар (CRUD)'},
]

# 2. FastAPI тиркемесин инициализациялоо
app = FastAPI(
    title='GoodsLogistics API',
    description='GoodsLogistics платформасынын толук REST API кызматы',
    version='1.0.0',
    openapi_tags=openapi_tags
)

# 3. CORS орнотуулары
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

# 4. Негизги роутерлерди туташтыруу
app.include_router(auth_router)
app.include_router(user_router, prefix='/user')
app.include_router(category_router, prefix='/category')
app.include_router(city_router, prefix='/city')
app.include_router(store_router, prefix='/store')
app.include_router(product_router, prefix='/product')
app.include_router(review_router, prefix='/review')
app.include_router(order_router, prefix='/order')

# 4.1 Көптүк түрдөгү алиастар (көптөгөн клиенттерге ыңгайлуулук үчүн)
app.include_router(user_router, prefix='/users', include_in_schema=False)
app.include_router(category_router, prefix='/categories', include_in_schema=False)
app.include_router(city_router, prefix='/cities', include_in_schema=False)
app.include_router(store_router, prefix='/stores', include_in_schema=False)
app.include_router(product_router, prefix='/products', include_in_schema=False)
app.include_router(review_router, prefix='/reviews', include_in_schema=False)
app.include_router(order_router, prefix='/orders', include_in_schema=False)

# 5. SQLAdmin админ-панелин орнотуу
setup_admin(app)


@app.get('/', include_in_schema=False)
async def root():
    return {
        'message': 'Кош келиңиз! GoodsLogistics API ийгиликтүү иштеп жатат.',
        'docs': '/docs',
        'redoc': '/redoc',
        'admin': '/admin'
    }


if __name__ == '__main__':
    uvicorn.run('main:app', host='127.0.0.1', port=8000, reload=True)
