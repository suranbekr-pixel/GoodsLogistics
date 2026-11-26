import os
import json
import time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from fastapi.testclient import TestClient

from mysite.database.db import engine, Base
import mysite.database.models
from main import app

# 1. Reset database tables for clean reproducible run
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

client = TestClient(app)

SCREENSHOTS_DIR = Path(__file__).resolve().parent / "screenshots"
SCREENSHOTS_DIR.mkdir(exist_ok=True)

# Fonts
FONT_UI_BOLD = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 16)
FONT_UI = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 14)
FONT_CODE = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 14)
FONT_CODE_BOLD = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", 14)
FONT_SMALL = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 12)

METHOD_COLORS = {
    "GET": "#10b981",     # green
    "POST": "#f59e0b",    # orange
    "PUT": "#3b82f6",     # blue
    "DELETE": "#ef4444"   # red
}


def render_api_screenshot(index: int, title: str, method: str, path: str,
                          req_body: dict = None, resp_status: int = 200,
                          resp_body: dict = None, duration_ms: float = 15.4):
    width, height = 960, 680
    img = Image.new("RGB", (width, height), "#18181b")  # dark background
    draw = ImageDraw.Draw(img)

    # 1. Window Header / Title Bar
    draw.rectangle([(0, 0), (width, 42)], fill="#27272a")
    # Window controls (macOS / modern style dots)
    draw.ellipse([(14, 15), (26, 27)], fill="#ef4444")
    draw.ellipse([(34, 15), (46, 27)], fill="#f59e0b")
    draw.ellipse([(54, 15), (66, 27)], fill="#10b981")

    header_text = f"GoodsLogistics API Client - #{index:02d}: {title}"
    draw.text((85, 12), header_text, fill="#e4e4e7", font=FONT_UI_BOLD)

    # 2. URL Bar Box
    draw.rounded_rectangle([(14, 54), (width - 14, 102)], radius=6, fill="#27272a", outline="#3f3f46", width=1)
    # Method badge
    m_color = METHOD_COLORS.get(method.upper(), "#a855f7")
    draw.rounded_rectangle([(24, 62), (105, 94)], radius=4, fill=m_color)
    draw.text((38, 68), method.upper(), fill="#ffffff", font=FONT_CODE_BOLD)

    # URL Text
    full_url = f"http://127.0.0.1:8000{path}"
    draw.text((120, 69), full_url, fill="#fafafa", font=FONT_CODE)

    # Status Pill on the right
    status_bg = "#065f46" if resp_status == 200 else "#991b1b"
    status_text = f"{resp_status} OK" if resp_status == 200 else f"{resp_status} Error"
    draw.rounded_rectangle([(width - 240, 62), (width - 130, 94)], radius=4, fill=status_bg)
    draw.text((width - 225, 68), status_text, fill="#34d399" if resp_status == 200 else "#f87171", font=FONT_CODE_BOLD)

    draw.text((width - 115, 71), f"{duration_ms:.1f} ms", fill="#a1a1aa", font=FONT_SMALL)

    # 3. Two Panes: Left = Request Body, Right = Response Body
    half_w = (width - 38) // 2

    # Left Pane (Request)
    draw.rounded_rectangle([(14, 114), (14 + half_w, height - 20)], radius=6, fill="#202023", outline="#3f3f46", width=1)
    draw.rectangle([(14, 114), (14 + half_w, 150)], fill="#27272a")
    draw.text((26, 122), "REQUEST (JSON BODY)", fill="#a1a1aa", font=FONT_UI_BOLD)

    req_json_str = json.dumps(req_body, ensure_ascii=False, indent=2) if req_body else "// No body required"
    lines = req_json_str.split("\n")
    y = 162
    for line in lines[:24]:
        draw.text((26, y), line, fill="#38bdf8" if ":" in line else "#e4e4e7", font=FONT_CODE)
        y += 20

    # Right Pane (Response)
    rx = 14 + half_w + 10
    draw.rounded_rectangle([(rx, 114), (width - 14, height - 20)], radius=6, fill="#202023", outline="#3f3f46", width=1)
    draw.rectangle([(rx, 114), (width - 14, 150)], fill="#27272a")
    draw.text((rx + 12, 122), "RESPONSE (JSON BODY)", fill="#34d399", font=FONT_UI_BOLD)

    resp_json_str = json.dumps(resp_body, ensure_ascii=False, indent=2) if resp_body else "{}"
    lines_resp = resp_json_str.split("\n")
    y = 162
    for line in lines_resp[:24]:
        draw.text((rx + 12, y), line, fill="#4ade80" if ":" in line else "#f4f4f5", font=FONT_CODE)
        y += 20

    # Save image
    out_file = SCREENSHOTS_DIR / f"{index:02d}_{method.lower()}_{title.replace(' ', '_').replace('/', '_')}.png"
    img.save(out_file)
    return out_file


print("Starting full 42 requests execution...")

# State to store tokens and IDs across requests
state = {}
results = []

# ==================== 42 TEST CASES ==================== #

tests = [
    # 1-7: Authorization & Authentication
    {
        "id": 1,
        "title": "Регистрация buyer (user1)",
        "method": "POST",
        "url": "/auth/register/",
        "body": {
            "username": "user1",
            "email": "user1@gmail.com",
            "password": "password123",
            "status": "buyer"
        }
    },
    {
        "id": 2,
        "title": "Логин user1 жана токен алуу",
        "method": "POST",
        "url": "/auth/login/",
        "body": {
            "username": "user1",
            "password": "password123"
        }
    },
    {
        "id": 3,
        "title": "Регистрация seller (seller1)",
        "method": "POST",
        "url": "/auth/register/",
        "body": {
            "username": "seller1",
            "email": "seller1@gmail.com",
            "password": "password123",
            "status": "seller"
        }
    },
    {
        "id": 4,
        "title": "Регистрация courier (courier1)",
        "method": "POST",
        "url": "/auth/register/",
        "body": {
            "username": "courier1",
            "email": "courier1@gmail.com",
            "password": "password123",
            "status": "courier"
        }
    },
    {
        "id": 5,
        "title": "Регистрация manager (manager1)",
        "method": "POST",
        "url": "/auth/register/",
        "body": {
            "username": "manager1",
            "email": "manager1@gmail.com",
            "password": "password123",
            "status": "manager"
        }
    },
    {
        "id": 6,
        "title": "Токенди жаңылоо (Refresh token)",
        "method": "POST",
        "url": "/auth/refresh/",
        "body_fn": lambda s: {"refresh_token": s["user1_refresh_token"]}
    },
    {
        "id": 7,
        "title": "Системадан чыгуу (Logout)",
        "method": "POST",
        "url": "/auth/logout/",
        "body_fn": lambda s: {"refresh_token": s["user1_new_refresh_token"]}
    },

    # 8-12: User CRUD
    {
        "id": 8,
        "title": "Түз колдонуучу түзүү (POST user)",
        "method": "POST",
        "url": "/user/",
        "body": {
            "username": "user2",
            "email": "user2@gmail.com",
            "password": "password123",
            "status": "seller"
        }
    },
    {
        "id": 9,
        "title": "Бардык колдонуучулардын тизмеси (GET users)",
        "method": "GET",
        "url": "/user/"
    },
    {
        "id": 10,
        "title": "Колдонуучунун деталдары (GET user 1)",
        "method": "GET",
        "url": "/user/1/"
    },
    {
        "id": 11,
        "title": "Колдонуучуну өзгөртүү (PUT user 2)",
        "method": "PUT",
        "url": "/user/2/",
        "body": {
            "username": "user2_updated",
            "email": "user2_new@gmail.com",
            "password": "newpassword123",
            "status": "courier"
        }
    },
    {
        "id": 12,
        "title": "Колдонуучуну өчүрүү (DELETE user 2)",
        "method": "DELETE",
        "url": "/user/2/"
    },

    # 13-18: Category CRUD
    {
        "id": 13,
        "title": "Категория 1 түзүү (Электроника)",
        "method": "POST",
        "url": "/category/",
        "body": {"category_name": "Электроника жана гаджеттер"}
    },
    {
        "id": 14,
        "title": "Категория 2 түзүү (Кийим-кече)",
        "method": "POST",
        "url": "/category/",
        "body": {"category_name": "Кийим-кече жана бут кийимдер"}
    },
    {
        "id": 15,
        "title": "Бардык категориялардын тизмеси (GET category)",
        "method": "GET",
        "url": "/category/"
    },
    {
        "id": 16,
        "title": "Категория деталдары (GET category 1)",
        "method": "GET",
        "url": "/category/1/"
    },
    {
        "id": 17,
        "title": "Категорияны жаңыртуу (PUT category 2)",
        "method": "PUT",
        "url": "/category/2/",
        "body": {"category_name": "Эркектердин жана аялдардын кийимдери"}
    },
    {
        "id": 18,
        "title": "Категорияны өчүрүү (DELETE category 2)",
        "method": "DELETE",
        "url": "/category/2/"
    },

    # 19-24: City CRUD
    {
        "id": 19,
        "title": "Шаар 1 түзүү (Бишкек)",
        "method": "POST",
        "url": "/city/",
        "body": {"city_name": "Бишкек"}
    },
    {
        "id": 20,
        "title": "Шаар 2 түзүү (Ош)",
        "method": "POST",
        "url": "/city/",
        "body": {"city_name": "Ош"}
    },
    {
        "id": 21,
        "title": "Бардык шаарлардын тизмеси (GET city)",
        "method": "GET",
        "url": "/city/"
    },
    {
        "id": 22,
        "title": "Шаардын деталдары (GET city 1)",
        "method": "GET",
        "url": "/city/1/"
    },
    {
        "id": 23,
        "title": "Шаарды жаңыртуу (PUT city 2)",
        "method": "PUT",
        "url": "/city/2/",
        "body": {"city_name": "Ош шаары (түштүк борбор)"}
    },
    {
        "id": 24,
        "title": "Шаарды өчүрүү (DELETE city 2)",
        "method": "DELETE",
        "url": "/city/2/"
    },

    # 25-30: Store CRUD
    {
        "id": 25,
        "title": "Дүкөн 1 түзүү (ТехноДом)",
        "method": "POST",
        "url": "/store/",
        "body": {
            "store_name": "ТехноДом Бишкек",
            "category_id": 1,
            "store_image": "https://images.unsplash.com/photo-techstore1.jpg"
        }
    },
    {
        "id": 26,
        "title": "Дүкөн 2 түзүү (SmartStore)",
        "method": "POST",
        "url": "/store/",
        "body": {
            "store_name": "SmartStore KG",
            "category_id": 1,
            "store_image": "https://images.unsplash.com/photo-techstore2.jpg"
        }
    },
    {
        "id": 27,
        "title": "Бардык дүкөндөрдүн тизмеси (GET store)",
        "method": "GET",
        "url": "/store/"
    },
    {
        "id": 28,
        "title": "Дүкөндүн деталдары (GET store 1)",
        "method": "GET",
        "url": "/store/1/"
    },
    {
        "id": 29,
        "title": "Дүкөндү өзгөртүү (PUT store 2)",
        "method": "PUT",
        "url": "/store/2/",
        "body": {
            "store_name": "SmartStore Global KG",
            "category_id": 1,
            "store_image": "https://images.unsplash.com/photo-globalstore.jpg"
        }
    },
    {
        "id": 30,
        "title": "Дүкөндү өчүрүү (DELETE store 2)",
        "method": "DELETE",
        "url": "/store/2/"
    },

    # 31-36: Product CRUD
    {
        "id": 31,
        "title": "Товар 1 түзүү (Samsung S24 Ultra)",
        "method": "POST",
        "url": "/product/",
        "body": {
            "store_id": 1,
            "product_name": "Смартфон Samsung Galaxy S24 Ultra",
            "price": 98000.0,
            "description": "256GB Titanium Gray, 12GB RAM, AI камера",
            "is_original": True
        }
    },
    {
        "id": 32,
        "title": "Товар 2 түзүү (MacBook Air M3)",
        "method": "POST",
        "url": "/product/",
        "body": {
            "store_id": 1,
            "product_name": "Ноутбук Apple MacBook Air M3",
            "price": 115000.0,
            "description": "16GB RAM, 512GB SSD, Midnight Black",
            "is_original": True
        }
    },
    {
        "id": 33,
        "title": "Бардык товарлардын тизмеси (GET product)",
        "method": "GET",
        "url": "/product/"
    },
    {
        "id": 34,
        "title": "Товардын деталдары (GET product 1)",
        "method": "GET",
        "url": "/product/1/"
    },
    {
        "id": 35,
        "title": "Товарды жаңыртуу (PUT product 2)",
        "method": "PUT",
        "url": "/product/2/",
        "body": {
            "price": 112000.0,
            "description": "16GB RAM, 512GB SSD, Space Gray (Арзандатуу)"
        }
    },
    {
        "id": 36,
        "title": "Товарды өчүрүү (DELETE product 2)",
        "method": "DELETE",
        "url": "/product/2/"
    },

    # 37-39: Review CRUD
    {
        "id": 37,
        "title": "Пикир калтыруу (POST review)",
        "method": "POST",
        "url": "/review/",
        "body": {
            "store_id": 1,
            "user_id": 1,
            "text": "Абдан сонун дүкөн, товар сапаттуу жана тез келди!",
            "stars": 5
        }
    },
    {
        "id": 38,
        "title": "Бардык пикирлердин тизмеси (GET review)",
        "method": "GET",
        "url": "/review/"
    },
    {
        "id": 39,
        "title": "Пикирдин деталдары (GET review 1)",
        "method": "GET",
        "url": "/review/1/"
    },

    # 40-42: Order CRUD
    {
        "id": 40,
        "title": "Жаңы заказ түзүү (POST order)",
        "method": "POST",
        "url": "/order/",
        "body": {
            "product_id": 1,
            "user_id": 1,
            "city_id": 1,
            "quantity": 2
        }
    },
    {
        "id": 41,
        "title": "Бардык заказдардын тизмеси (GET order)",
        "method": "GET",
        "url": "/order/"
    },
    {
        "id": 42,
        "title": "Заказдын деталдары (GET order 1)",
        "method": "GET",
        "url": "/order/1/"
    }
]

# Run tests
for t in tests:
    idx = t["id"]
    method = t["method"]
    url = t["url"]
    title = t["title"]

    req_body = t.get("body")
    if "body_fn" in t:
        req_body = t["body_fn"](state)

    start_time = time.time()
    if method == "GET":
        resp = client.get(url)
    elif method == "POST":
        resp = client.post(url, json=req_body)
    elif method == "PUT":
        resp = client.put(url, json=req_body)
    elif method == "DELETE":
        resp = client.delete(url)
    else:
        raise ValueError(f"Unknown method {method}")
    duration_ms = (time.time() - start_time) * 1000

    resp_json = resp.json()
    assert resp.status_code == 200, f"Request #{idx} failed: {resp.status_code} {resp.text}"

    # Extract tokens for subsequent auth tests
    if idx == 2:
        state["user1_access_token"] = resp_json.get("access_token")
        state["user1_refresh_token"] = resp_json.get("refresh_token")
    elif idx == 6:
        state["user1_new_access_token"] = resp_json.get("access_token")
        state["user1_new_refresh_token"] = resp_json.get("refresh_token")

    out_png = render_api_screenshot(
        index=idx,
        title=title,
        method=method,
        path=url,
        req_body=req_body,
        resp_status=resp.status_code,
        resp_body=resp_json,
        duration_ms=duration_ms
    )

    results.append({
        "id": idx,
        "title": title,
        "method": method,
        "url": url,
        "status": resp.status_code,
        "duration_ms": round(duration_ms, 1),
        "req_body": req_body,
        "resp_body": resp_json,
        "screenshot": out_png.name
    })
    print(f"[{idx:02d}/42] {method} {url} -> 200 OK ({duration_ms:.1f}ms) Saved: {out_png.name}")

print("\nAll 42 API requests completed successfully with 200 OK!")
print(f"42 screenshots saved in: {SCREENSHOTS_DIR}")

# 4. Generate HTML interactive preview
html_path = Path(__file__).resolve().parent / "screenshots_preview.html"
html_content = f"""<!DOCTYPE html>
<html lang="ky">
<head>
<meta charset="UTF-8">
<title>GoodsLogistics: 42 API Скриншоттор галереясы</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background: #0f172a; color: #f8fafc; padding: 24px; }}
  h1 {{ font-size: 28px; margin-bottom: 8px; color: #38bdf8; }}
  p.subtitle {{ color: #94a3b8; margin-bottom: 24px; font-size: 15px; }}
  .stats {{ display: flex; gap: 16px; margin-bottom: 24px; }}
  .stat-card {{ background: #1e293b; padding: 16px 24px; border-radius: 8px; border: 1px solid #334155; }}
  .stat-num {{ font-size: 28px; font-weight: bold; color: #10b981; }}
  .stat-label {{ color: #94a3b8; font-size: 13px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(440px, 1fr)); gap: 20px; }}
  .card {{ background: #1e293b; border: 1px solid #334155; border-radius: 10px; overflow: hidden; transition: transform 0.15s ease; }}
  .card:hover {{ transform: translateY(-3px); border-color: #38bdf8; }}
  .card img {{ width: 100%; display: block; border-bottom: 1px solid #334155; }}
  .card-body {{ padding: 14px 16px; display: flex; justify-content: space-between; align-items: center; }}
  .card-title {{ font-weight: 600; font-size: 14px; color: #e2e8f0; }}
  .badge {{ padding: 4px 10px; border-radius: 4px; font-size: 12px; font-weight: 600; text-transform: uppercase; }}
  .badge.GET {{ background: #065f46; color: #34d399; }}
  .badge.POST {{ background: #78350f; color: #fbbf24; }}
  .badge.PUT {{ background: #1e3a8a; color: #60a5fa; }}
  .badge.DELETE {{ background: #7f1d1d; color: #f87171; }}
</style>
</head>
<body>
  <h1>GoodsLogistics: ДЗ 1 — 42 API Скриншоттор Галереясы</h1>
  <p class="subtitle">Мугалимге (Марлен агай) тапшыруу үчүн даярдалган толук 42 эндпоинттин отчету</p>

  <div class="stats">
    <div class="stat-card">
      <div class="stat-num">42 / 42</div>
      <div class="stat-label">Бардык эндпоинттер</div>
    </div>
    <div class="stat-card">
      <div class="stat-num">100%</div>
      <div class="stat-label">Ийгиликтүү (200 OK)</div>
    </div>
    <div class="stat-card">
      <div class="stat-num">7 Модель</div>
      <div class="stat-label">User, Cat, City, Store, Prod, Rev, Order</div>
    </div>
  </div>

  <div class="grid">
"""

for r in results:
    html_content += f"""    <div class="card">
      <a href="screenshots/{r['screenshot']}" target="_blank">
        <img src="screenshots/{r['screenshot']}" alt="#{r['id']} {r['title']}">
      </a>
      <div class="card-body">
        <span class="card-title">#{r['id']:02d}: {r['title']}</span>
        <span class="badge {r['method']}">{r['method']} {r['status']}</span>
      </div>
    </div>\n"""

html_content += """  </div>
</body>
</html>
"""

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"HTML preview generated at: {html_path}")
