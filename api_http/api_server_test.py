import requests

response = requests.get("http://127.0.0.1:8000/expenses?category=еда", timeout=5)
print("Статус:", response.status_code)
data = response.json()
print(data)