from datetime import datetime, timezone
from sqlmodel import SQLModel, Field, Relationship
from services.isbn_gen import generate_book_id
from typing import Optional, List

class BookBase(SQLModel):
    title: str
    author: str | None = None 
    total_copies: int
    available_copies: int

class Book(BookBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    isbn: str = Field(default_factory=generate_book_id, unique=True)

    #Book can have multiple loans
    loans: List["Loan"] = Relationship(back_populates="book")

class BookCreate(BookBase):
    pass

class BookRead(BookBase):
    id: int
    isbn: str

class BookUpdate(SQLModel):
    title: Optional[str] = None
    author: Optional[str] = None
    total_copies: Optional[int] = None
    available_copies: Optional[int] = None

class MemberBase(SQLModel):
    name: str
    email: str = Field(unique=True)
    active: bool = True

class Member(MemberBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    join_date: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    #Member can have multiple loans
    loans: List["Loan"] = Relationship(back_populates="member")

class MemberCreate(MemberBase):
    pass

class MemberRead(MemberBase):
    id: int
    join_date: datetime

class MemberUpdate(SQLModel):
    name: str | None = None
    email: str | None = None
    active: bool | None = None

class LoanBase(SQLModel):
    book_id: int = Field(foreign_key="book.id")
    member_id: int = Field(foreign_key="member.id")
    status: str = "Active"

class Loan(LoanBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    borrowed_date: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    due_date: datetime
    returned_date: datetime | None = None

    #Loan belongs to a book and a member
    book: Optional[Book] = Relationship(back_populates="loans")
    member: Optional[Member] = Relationship(back_populates="loans")

class LoanCreate(SQLModel):
    book_id: int
    member_id: int
    due_date: datetime

class LoanRead(LoanBase):
    id: int
    borrowed_date: datetime
    due_date: datetime
    returned_date: datetime | None

class LoanUpdate(SQLModel):
    status: str | None = None
    returned_date: datetime | None = None

class LoanReadWithDetails(LoanRead):
    book: BookRead
    member: MemberRead