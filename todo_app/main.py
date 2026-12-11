import os
import sqlite3
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, List

# Директория для данных монтируется как том при запуске контейнера (по умолчанию /app/data).
DB_DIR = os.environ.get("DB_DIR", "/app/data")
DB_PATH = os.path.join(DB_DIR, "todo.db")

os.makedirs(DB_DIR, exist_ok=True)

app = FastAPI(
    title="ToDo Service",
    description="CRUD-операции для списка задач с хранением данных в SQLite.",
    version="1.0.0",
)


class ItemBase(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False


class ItemCreate(ItemBase):
    pass


class Item(ItemBase):
    id: int

    class Config:
        from_attributes = True


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db() -> None:
    """Создаёт таблицу задач, если она ещё не существует."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                completed INTEGER DEFAULT 0
            )
            """
        )
        conn.commit()


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.post("/items", response_model=Item, status_code=201, summary="Создать задачу")
def create_item(item: ItemCreate, db: sqlite3.Connection = Depends(get_db)):
    cur = db.execute(
        "INSERT INTO items (title, description, completed) VALUES (?, ?, ?)",
        (item.title, item.description, int(item.completed)),
    )
    db.commit()
    item_id = cur.lastrowid
    row = db.execute(
        "SELECT id, title, description, completed FROM items WHERE id = ?", (item_id,)
    ).fetchone()
    return dict(row)


@app.get("/items", response_model=List[Item], summary="Получить список всех задач")
def list_items(db: sqlite3.Connection = Depends(get_db)):
    rows = db.execute(
        "SELECT id, title, description, completed FROM items ORDER BY id"
    ).fetchall()
    return [dict(r) for r in rows]


@app.get("/items/{item_id}", response_model=Item, summary="Получить задачу по ID")
def get_item(item_id: int, db: sqlite3.Connection = Depends(get_db)):
    row = db.execute(
        "SELECT id, title, description, completed FROM items WHERE id = ?", (item_id,)
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return dict(row)


@app.put("/items/{item_id}", response_model=Item, summary="Обновить задачу по ID")
def update_item(item_id: int, item: ItemCreate, db: sqlite3.Connection = Depends(get_db)):
    exists = db.execute("SELECT id FROM items WHERE id = ?", (item_id,)).fetchone()
    if exists is None:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    db.execute(
        "UPDATE items SET title = ?, description = ?, completed = ? WHERE id = ?",
        (item.title, item.description, int(item.completed), item_id),
    )
    db.commit()
    row = db.execute(
        "SELECT id, title, description, completed FROM items WHERE id = ?", (item_id,)
    ).fetchone()
    return dict(row)


@app.delete("/items/{item_id}", status_code=204, summary="Удалить задачу")
def delete_item(item_id: int, db: sqlite3.Connection = Depends(get_db)):
    exists = db.execute("SELECT id FROM items WHERE id = ?", (item_id,)).fetchone()
    if exists is None:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    db.execute("DELETE FROM items WHERE id = ?", (item_id,))
    db.commit()
    return None