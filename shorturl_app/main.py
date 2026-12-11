import os
import secrets
import sqlite3
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl

# Директория для данных монтируется как том при запуске контейнера (по умолчанию /app/data).
DB_DIR = os.environ.get("DB_DIR", "/app/data")
DB_PATH = os.path.join(DB_DIR, "shorturl.db")

os.makedirs(DB_DIR, exist_ok=True)

app = FastAPI(
    title="Short URL Service",
    description="Сервис сокращения ссылок с перенаправлением и статистикой, данные в SQLite.",
    version="1.0.0",
)


class UrlRequest(BaseModel):
    url: HttpUrl


class UrlResponse(BaseModel):
    short_id: str
    short_url: str
    full_url: str


class StatsResponse(BaseModel):
    short_id: str
    full_url: str
    created_at: str
    clicks: int


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db() -> None:
    """Создаёт таблицу сокращённых ссылок, если она ещё не существует."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS urls (
                short_id TEXT PRIMARY KEY,
                full_url TEXT NOT NULL,
                created_at TEXT NOT NULL,
                clicks INTEGER DEFAULT 0
            )
            """
        )
        conn.commit()


@app.on_event("startup")
def on_startup() -> None:
    init_db()


def generate_short_id(db: sqlite3.Connection) -> str:
    while True:
        short_id = secrets.token_urlsafe(6)[:8]
        exists = db.execute("SELECT 1 FROM urls WHERE short_id = ?", (short_id,)).fetchone()
        if not exists:
            return short_id


@app.post("/shorten", response_model=UrlResponse, summary="Сократить URL")
def shorten_url(payload: UrlRequest, request: Request, db: sqlite3.Connection = Depends(get_db)):
    short_id = generate_short_id(db)
    created_at = datetime.now(timezone.utc).isoformat()
    db.execute(
        "INSERT INTO urls (short_id, full_url, created_at, clicks) VALUES (?, ?, ?, 0)",
        (short_id, str(payload.url), created_at),
    )
    db.commit()
    base = str(request.base_url).rstrip("/")
    short_url = f"{base}/{short_id}"
    return UrlResponse(short_id=short_id, short_url=short_url, full_url=str(payload.url))


@app.get("/{short_id}", summary="Перенаправить по полному URL")
def redirect_to(short_id: str, db: sqlite3.Connection = Depends(get_db)):
    row = db.execute("SELECT full_url FROM urls WHERE short_id = ?", (short_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Короткая ссылка не найдена")
    db.execute("UPDATE urls SET clicks = clicks + 1 WHERE short_id = ?", (short_id,))
    db.commit()
    return RedirectResponse(url=row["full_url"], status_code=307)


@app.get("/stats/{short_id}", response_model=StatsResponse, summary="Информация о ссылке")
def get_stats(short_id: str, db: sqlite3.Connection = Depends(get_db)):
    row = db.execute(
        "SELECT short_id, full_url, created_at, clicks FROM urls WHERE short_id = ?",
        (short_id,),
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Короткая ссылка не найдена")
    return dict(row)