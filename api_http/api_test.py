import requests

url = "https://jsonplaceholder.typicode.com/todos/1"
response = requests.get(url, timeout=5)

print("Статус:", response.status_code)

data = response.json()
print("Что пришло:", data)
print("Какие ключи:", list(data.keys()))
print("Заголовок:", data["title"])