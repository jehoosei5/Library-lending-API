from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from database import get_session
from schema import LoanCreate, LoanRead, Loan, LoanUpdate, Book, LoanReadWithDetails, Member
from typing import Optional
from sqlalchemy.orm import joinedload
from datetime import datetime, timezone

#create a router for loan-related endpoints
app = APIRouter(
    prefix="/loans",
    tags=["Loans"]
)

#create a loan
@app.post("/", response_model=LoanRead)
def create_loan(loan: LoanCreate, session: Session = Depends(get_session)):
    db_loan = Loan.model_validate(loan)
    
    # 1. Check if the Member exists
    member = session.get(Member, db_loan.member_id)
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
        
    # 2. Check if the Book is available
    book = session.get(Book, db_loan.book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    if book.available_copies < 1:
        raise HTTPException(status_code=400, detail="No available copies of the book for loan")
    
    # 3. Execute the transaction
    book.available_copies -= 1
    session.add(db_loan)
    session.commit()
    session.refresh(db_loan)
    
    return db_loan

#list all loans with pagination
@app.get("/", response_model=list[LoanRead])
def list_loans(skip: int, limit: int, session: Session = Depends(get_session)):
    query = select(Loan).offset(skip).limit(limit)
    loans = session.exec(query).all()
    return loans

#get loan
@app.get("/get_loan", response_model=list[LoanReadWithDetails])
def get_loan(
    loan_id: Optional[int] = Query(None, description="The ID of the loan to retrieve"),
    member_id: Optional[int] = Query(None, description="The ID of the member associated with the loan"),
    book_id: Optional[int] = Query(None, description="The ID of the book associated with the loan"),
    session: Session = Depends(get_session)
):
    # .options(joinedload(...)) forces the database to fetch the related data immediately
    query = select(Loan).options(
        joinedload(Loan.book),
        joinedload(Loan.member)
    )

    if loan_id is not None:
        query = query.where(Loan.id == loan_id)

    if member_id is not None:
        query = query.where(Loan.member_id == member_id)

    if book_id is not None:
        query = query.where(Loan.book_id == book_id)

    loans = session.exec(query).all()
    
    if not loans:
        raise HTTPException(status_code=404, detail="Loan not found")
        
    return loans    

#update a loan
@app.patch("/{loan_id}", response_model=LoanRead)
def update_loan(loan_id: int, loan: LoanUpdate, session: Session = Depends(get_session)):
    db_loan = session.get(Loan, loan_id)
    if not db_loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    loan_data = loan.model_dump(exclude_unset=True)
    for key, value in loan_data.items():
        setattr(db_loan, key, value)
    session.add(db_loan)
    session.commit()
    session.refresh(db_loan)
    return db_loan

#delete a loan
@app.delete("/{loan_id}", response_model=LoanRead)
def delete_loan(loan_id: int, session: Session = Depends(get_session)):
    db_loan = session.get(Loan, loan_id)
    if not db_loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    session.delete(db_loan)
    session.commit()
    return db_loan

#return a loan
@app.post("/{loan_id}/return", response_model=LoanRead)
def return_loan(loan_id: int, session: Session = Depends(get_session)):
    db_loan = session.get(Loan, loan_id)
    if not db_loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    if db_loan.status == "Returned":
        raise HTTPException(status_code=400, detail="Loan has already been returned")
    
    #update the status of the loan to "Returned" and set the returned_date to the current date
    db_loan.status = "Returned"
    db_loan.returned_date = datetime.now(timezone.utc)
    
    #increase the available copies of the book by 1
    book = session.get(Book, db_loan.book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    book.available_copies += 1
    
    session.add(db_loan)
    session.commit()
    session.refresh(db_loan)
    return db_loan

