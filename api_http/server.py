import psycopg2
from fastapi import FastAPI, HTTPException
from datetime import datetime

app = FastAPI()

from pydantic import BaseModel, field_validator

class ExpenseCreate(BaseModel):
    amount: int
    category: str
    date: str
    comment: str | None = None

    @field_validator("date")
    @classmethod
    def check_date(cls, value: str) -> str:
        try:
            datetime.strptime(value, "%Y-%m-%d")
            return value
        except ValueError:
            raise ValueError("Дата должна быть в формате ГГГГ-ММ-ДД и реально существовать")

    @field_validator("amount")
    @classmethod
    def check_amount(cls, value: int) -> int:
        if value <= 0:
            raise ValueError("Сумма должна быть больше 0")
        return value

    @field_validator("category")
    @classmethod
    def check_category(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Категория не может быть пустой")
        return value

# Твои параметры из expense-tracker
DSN = "dbname=expenses user=lab_test password=lab_test host=localhost port=5432 client_encoding=UTF8"

@app.get("/expenses")
def get_expenses(category: str | None = None):
    # 1. Подключаемся к базе
    connection = psycopg2.connect(DSN)
    cursor = connection.cursor()

    # 2. Делаем SELECT
    if category:
        sql = "SELECT id, amount, category, date, comment FROM expenses WHERE category = %s ORDER BY id"
        cursor.execute(sql,(category,))
        rows = cursor.fetchall()
    else:
        cursor.execute("SELECT id, amount, category, date, comment FROM expenses ORDER BY id")
        rows = cursor.fetchall()

    # 3. Закрываем соединение
    cursor.close()
    connection.close()

    # 4. Превращаем кортежи в список словарей (чтобы был понятный JSON с ключами)
    result = []
    for row in rows:
        result.append({
            "id": row[0],
            "amount": row[1],
            "category": row[2],
            "date": row[3],
            "comment": row[4]
        })

    return result

@app.post("/expenses")
def create_expense(expense: ExpenseCreate):
    connection = psycopg2.connect(DSN)
    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO expenses (amount, category, date, comment) VALUES (%s, %s, %s, %s) RETURNING id",
        (expense.amount, expense.category, expense.date, expense.comment)
    )
    new_id = cursor.fetchone()[0]

    connection.commit()
    cursor.close()
    connection.close()

    return {"id": new_id, **expense.model_dump()}

@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int):
    connection = psycopg2.connect(DSN)
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM expenses WHERE id = %s RETURNING id",
        (expense_id,)
    )
    deleted = cursor.fetchone()

    connection.commit()
    cursor.close()
    connection.close()

    if deleted is None:
        raise HTTPException(status_code=404, detail="Расход с таким id не найден")

    return {"message": f"Расход с id={expense_id} удалён"}

@app.put("/expenses/{expense_id}")
def update_expense(expense_id: int, expense: ExpenseCreate):
    connection = psycopg2.connect(DSN)
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE expenses
        SET amount = %s, category = %s, date = %s, comment = %s
        WHERE id = %s
        RETURNING id
        """,
        (expense.amount, expense.category, expense.date, expense.comment, expense_id)
    )
    updated = cursor.fetchone()

    connection.commit()
    cursor.close()
    connection.close()

    if updated is None:
        raise HTTPException(status_code=404, detail="Расход с таким id не найден")

    return {"id": expense_id, **expense.model_dump()}