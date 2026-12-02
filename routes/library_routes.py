from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from database import get_session
from schema import BookCreate, BookRead, Book
from typing import Optional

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

#get book
@app.get("/books/get_book", response_model=list[BookRead])
def get_book(
    book_id: Optional[int] = Query(None, description="The ID of the book to retrieve"),
    isbn: Optional[str] = Query(None, description="The ISBN of the book to retrieve"),
    title: Optional[str] = Query(None, description="The title of the book to retrieve"),
    author: Optional[str] = Query(None, description="The author of the book to retrieve"),
    session: Session = Depends(get_session)
):
    
    query = select(Book)
    
    if book_id is not None:
        query = query.where(Book.id == book_id)
        
    if isbn is not None:
        query = query.where(Book.isbn == isbn)
        
    if title is not None:
        query = query.where(Book.title.ilike(f"%{title}%"))
        
    if author is not None:
        query = query.where(Book.author.ilike(f"%{author}%"))
    books = session.exec(query).all()
    if not books:
        raise HTTPException(status_code=404, detail="Book not found")
    return books
    

    
    
