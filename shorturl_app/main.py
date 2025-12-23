from datetime import datetime
from typing import Generator, Optional
import os
import secrets
import string

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl
from sqlalchemy import Column, DateTime, Integer, String, create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, declarative_base, sessionmaker


DB_DIR = os.path.join(os.path.dirname(__file__), "data")
DB_PATH = os.path.join(DB_DIR, "app.db")
os.makedirs(DB_DIR, exist_ok=True)

engine = create_engine(
    f"sqlite:///{DB_PATH}", connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class ShortURL(Base):
    __tablename__ = "short_urls"

    id = Column(Integer, primary_key=True, index=True)
    short_id = Column(String(12), unique=True, index=True, nullable=False)
    original_url = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    clicks = Column(Integer, default=0, nullable=False)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def generate_short_id(length: int = 6) -> str:
    alphabet = string.ascii_letters + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))


class URLCreate(BaseModel):
    url: HttpUrl


class URLStats(BaseModel):
    short_id: str
    original_url: str
    created_at: datetime
    clicks: int

    class Config:
        from_attributes = True


app = FastAPI(title="Short URL Service", version="1.0.0")


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)


@app.post("/shorten", response_model=URLStats, status_code=status.HTTP_201_CREATED)
def create_short_url(payload: URLCreate, db: Session = Depends(get_db)) -> ShortURL:
    # Try up to a few times to avoid rare collisions.
    for _ in range(5):
        candidate = generate_short_id()
        record = ShortURL(short_id=candidate, original_url=str(payload.url))
        db.add(record)
        try:
            db.commit()
            db.refresh(record)
            return record
        except IntegrityError:
            db.rollback()
            continue
    raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create short URL")


@app.get("/{short_id}", status_code=status.HTTP_307_TEMPORARY_REDIRECT)
def redirect_to_original(short_id: str, db: Session = Depends(get_db)) -> RedirectResponse:
    record: Optional[ShortURL] = db.query(ShortURL).filter(ShortURL.short_id == short_id).first()
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Short URL not found")
    record.clicks += 1
    db.commit()
    db.refresh(record)
    return RedirectResponse(url=record.original_url, status_code=status.HTTP_307_TEMPORARY_REDIRECT)


@app.get("/stats/{short_id}", response_model=URLStats)
def get_stats(short_id: str, db: Session = Depends(get_db)) -> ShortURL:
    record = db.query(ShortURL).filter(ShortURL.short_id == short_id).first()
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Short URL not found")
    return record


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


