from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from database import get_session
from schema import BookCreate, BookRead, Book

app = APIRouter(
    prefix="/library",
    tags=["Library"]
)

#create a book
@app.post("/books", response_model=BookRead)
def create_book(book: BookCreate, session: Session = Depends(get_session)):
    db_book = Book.model_validate(book)
    session.add(db_book)
    session.commit()
    session.refresh(db_book)
    return db_book

#list all books
@app.get("/books", response_model=list[BookRead])
def list_books(session: Session = Depends(get_session)):
    query = select(Book)
    books = session.exec(query).all()
    return books
