import string
import random
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from database import Base, engine, SessionLocal
from models import ShortURL
from schemas import ShortenRequest, ShortenResponse


Base.metadata.create_all(bind=engine)

app = FastAPI(title="Short URL Service")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def generate_short_id(length: int = 6) -> str:
    chars = string.ascii_letters + string.digits
    return "".join(random.choice(chars) for _ in range(length))


@app.post("/shorten", response_model=ShortenResponse)
def shorten_url(request: ShortenRequest, db: Session = Depends(get_db)):
    short_id = generate_short_id()
    while db.query(ShortURL).filter(ShortURL.short_id == short_id).first():
        short_id = generate_short_id()

    url = ShortURL(short_id=short_id, full_url=request.url)

    db.add(url)
    db.commit()
    db.refresh(url)

    return url


@app.get("/{short_id}")
def redirect_to_url(short_id: str, db: Session = Depends(get_db)):
    url = db.query(ShortURL).filter(ShortURL.short_id == short_id).first()
    if not url:
        raise HTTPException(status_code=404, detail="Short URL not found")

    return RedirectResponse(url.full_url)


@app.get("/stats/{short_id}", response_model=ShortenResponse)
def get_stats(short_id: str, db: Session = Depends(get_db)):
    url = db.query(ShortURL).filter(ShortURL.short_id == short_id).first()
    if not url:
        raise HTTPException(status_code=404, detail="Short URL not found")

    return url
