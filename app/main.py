import os
import time
from contextlib import asynccontextmanager

import psycopg2
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/appdb"
)


def get_conn():
    return psycopg2.connect(DATABASE_URL)


def init_db():
    # Невеликий retry на випадок, якщо БД ще стартує
    for attempt in range(10):
        try:
            with get_conn() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        CREATE TABLE IF NOT EXISTS items (
                            id SERIAL PRIMARY KEY,
                            title TEXT NOT NULL,
                            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                        );
                        """
                    )
            return
        except Exception:
            if attempt == 9:
                raise
            time.sleep(2)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Cloud Lab 1 API", lifespan=lifespan)


class ItemCreate(BaseModel):
    title: str


@app.get("/health")
def health():
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
        return {"status": "ok", "db": "connected"}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"DB error: {e}")


@app.get("/items")
def list_items():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, title, created_at FROM items ORDER BY id DESC;")
            rows = cur.fetchall()
    return [
        {"id": r[0], "title": r[1], "created_at": r[2].isoformat()} for r in rows
    ]


@app.post("/items", status_code=201)
def create_item(item: ItemCreate):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO items (title) VALUES (%s) RETURNING id, title, created_at;",
                (item.title,),
            )
            r = cur.fetchone()
    return {"id": r[0], "title": r[1], "created_at": r[2].isoformat()}