from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


# -------------------------
# Book Schemas
# -------------------------

class BookBase(BaseModel):
    title: str
    author: str
    isbn: str
    publication_year: int
    total_copies: int


class BookCreate(BookBase):
    """
    Schema used when creating a new book.
    available_copies is derived from total_copies internally.
    """
    pass


class Book(BookBase):
    id: int
    available_copies: int

    class Config:
        orm_mode = True


# -------------------------
# User Schemas
# -------------------------

class UserBase(BaseModel):
    name: str
    email: EmailStr


class UserCreate(UserBase):
    pass


class User(UserBase):
    id: int

    class Config:
        orm_mode = True


# -------------------------
# Loan Schemas
# -------------------------

class LoanBase(BaseModel):
    book_id: int
    user_id: int
    borrow_date: datetime
    due_date: datetime
    return_date: Optional[datetime]
    status: str


class LoanCreate(BaseModel):
    """
    Used internally when borrowing a book.
    Dates and status are set by the system.
    """
    book_id: int
    user_id: int


class Loan(LoanBase):
    id: int

    class Config:
        orm_mode = True


# -------------------------
# Request Schemas
# -------------------------

class BookBorrowRequest(BaseModel):
    user_id: int


class BookReturnRequest(BaseModel):
    loan_id: int
