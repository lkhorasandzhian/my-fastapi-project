from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import engine, SessionLocal
from models import TodoItem
from schemas import TodoCreate, TodoUpdate, TodoResponse
from database import Base

Base.metadata.create_all(bind=engine)

app = FastAPI(title="TODO Service")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/items", response_model=TodoResponse)
def create_item(item: TodoCreate, db: Session = Depends(get_db)):
    db_item = TodoItem(
        title=item.title,
        description=item.description,
        completed=item.completed
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


@app.get("/items", response_model=list[TodoResponse])
def get_items(db: Session = Depends(get_db)):
    return db.query(TodoItem).all()


@app.get("/items/{item_id}", response_model=TodoResponse)
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(TodoItem).filter(TodoItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@app.put("/items/{item_id}", response_model=TodoResponse)
def update_item(item_id: int, updated_item: TodoUpdate, db: Session = Depends(get_db)):
    item = db.query(TodoItem).filter(TodoItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    item.title = updated_item.title
    item.description = updated_item.description
    item.completed = updated_item.completed

    db.commit()
    db.refresh(item)
    return item


@app.delete("/items/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(TodoItem).filter(TodoItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    db.delete(item)
    db.commit()
    return {"detail": "Item deleted"}
