import json
from pathlib import Path
import generate_42_screenshots as g

collection = {
    "info": {
        "_postman_id": "goodslogistics-api-42",
        "name": "GoodsLogistics API (42 Requests)",
        "description": "GoodsLogistics ДЗ 1 долбоору үчүн толук 42 суроо-талап (Postman Collection)",
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
    },
    "variable": [
        {"key": "base_url", "value": "http://127.0.0.1:8000", "type": "string"},
        {"key": "access_token", "value": "", "type": "string"},
        {"key": "refresh_token", "value": "", "type": "string"}
    ],
    "item": []
}

folders = {
    "1. Аутентификация (Auth)": list(range(1, 8)),
    "2. Колдонуучулар (User CRUD)": list(range(8, 13)),
    "3. Категориялар (Category CRUD)": list(range(13, 19)),
    "4. Шаарлар (City CRUD)": list(range(19, 25)),
    "5. Дүкөндөр (Store CRUD)": list(range(25, 31)),
    "6. Товарлар (Product CRUD)": list(range(31, 37)),
    "7. Пикирлер (Review CRUD)": list(range(37, 40)),
    "8. Заказдар (Order CRUD)": list(range(40, 43))
}

test_map = {t["id"]: t for t in g.tests}

for folder_title, ids in folders.items():
    folder_obj = {
        "name": folder_title,
        "item": []
    }
    for tid in ids:
        t = test_map[tid]
        method = t["method"]
        title = t["title"]
        url_path = t["url"].strip("/")
        url_parts = url_path.split("/") if url_path else []

        body_dict = t.get("body")
        if "body_fn" in t:
            body_dict = {"refresh_token": "{{refresh_token}}"}

        req_item = {
            "name": f"#{tid:02d}: {title}",
            "request": {
                "method": method,
                "header": [
                    {"key": "Content-Type", "value": "application/json", "type": "text"}
                ],
                "url": {
                    "raw": "{{base_url}}" + t["url"],
                    "host": ["{{base_url}}"],
                    "path": url_parts
                }
            }
        }

        if body_dict:
            req_item["request"]["body"] = {
                "mode": "raw",
                "raw": json.dumps(body_dict, ensure_ascii=False, indent=2),
                "options": {
                    "raw": {"language": "json"}
                }
            }

        if tid == 2:
            req_item["event"] = [{
                "listen": "test",
                "script": {
                    "type": "text/javascript",
                    "exec": [
                        "var jsonData = pm.response.json();",
                        "if (jsonData.access_token) {",
                        "    pm.collectionVariables.set('access_token', jsonData.access_token);",
                        "    pm.collectionVariables.set('refresh_token', jsonData.refresh_token);",
                        "}"
                    ]
                }
            }]

        folder_obj["item"].append(req_item)
    collection["item"].append(folder_obj)

out_path = Path(__file__).resolve().parent / "GoodsLogistics.postman_collection.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(collection, f, ensure_ascii=False, indent=2)

print("Postman collection successfully generated at:", out_path)
