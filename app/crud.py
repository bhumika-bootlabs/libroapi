from sqlalchemy.orm import Session #Database session per request
from sqlalchemy import select #Modern SQLAlchemy querying
from datetime import datetime, timedelta  #Borrow/return timestamps
from fastapi import HTTPException, status #API-level error handling

from app import models, schemas    #ORM entities and Input contracts


def create_book(db: Session, book: schemas.BookCreate):
    db_book = models.Book(
        title=book.title,
        author=book.author,
        isbn=book.isbn,
        publication_year=book.publication_year,
        total_copies=book.total_copies,
        available_copies=book.total_copies
    )

    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book

def get_book(db: Session, book_id: int):
    return db.get(models.Book, book_id)


def get_books(db: Session, skip: int = 0, limit: int = 100):
    return db.execute(
        select(models.Book).offset(skip).limit(limit)
    ).scalars().all()


def update_book(db: Session, book_id: int, book_update: schemas.BookCreate):
    book = db.get(models.Book, book_id)

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    diff = book_update.total_copies - book.total_copies

    book.title = book_update.title
    book.author = book_update.author
    book.isbn = book_update.isbn
    book.publication_year = book_update.publication_year
    book.total_copies = book_update.total_copies
    book.available_copies += diff

    if book.available_copies < 0:
        raise HTTPException(
            status_code=400,
            detail="Total copies cannot be less than borrowed copies"
        )

    db.commit()
    db.refresh(book)
    return book


def delete_book(db: Session, book_id: int):
    book = db.get(models.Book, book_id)

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    db.delete(book)
    db.commit()

# User CRUD Operations

def create_user(db: Session, user: schemas.UserCreate):
    db_user = models.User(
        name=user.name,
        email=user.email
    )

    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_user(db: Session, user_id: int):
    return db.get(models.User, user_id)


def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.execute(
        select(models.User).offset(skip).limit(limit)
    ).scalars().all()

# Loan Queries

def get_loan(db: Session, loan_id: int):
    return db.get(models.Loan, loan_id)


def get_loans(
    db: Session,
    user_id: int | None = None,
    book_id: int | None = None,
    status: str | None = None,
    skip: int = 0,
    limit: int = 100
):
    query = select(models.Loan)

    if user_id:
        query = query.where(models.Loan.user_id == user_id)
    if book_id:
        query = query.where(models.Loan.book_id == book_id)
    if status:
        query = query.where(models.Loan.status == status)

    return db.execute(
        query.offset(skip).limit(limit)
    ).scalars().all()

# TRANSACTIONAL LOGIC
# Borrow Book (Atomic Operation)

def borrow_book(db: Session, book_id: int, user_id: int):
    with db.begin_nested():
        book = db.execute(
            select(models.Book)
            .where(models.Book.id == book_id)
            .with_for_update()
        ).scalar_one_or_none()

        if not book:
            raise HTTPException(status_code=404, detail="Book not found")

        if book.available_copies <= 0:
            raise HTTPException(
                status_code=412,
                detail="No available copies to borrow"
            )

        user = db.get(models.User, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        book.available_copies -= 1

        loan = models.Loan(
            book_id=book_id,
            user_id=user_id,
            borrow_date=datetime.utcnow(),
            due_date=datetime.utcnow() + timedelta(days=14),
            status="borrowed"
        )

        db.add(book)
        db.add(loan)

        db.flush()


        return loan

# Return Book (Atomic Operation)
def return_book(db: Session, loan_id: int):
    with db.begin_nested():
        loan = db.execute(
            select(models.Loan)
            .where(models.Loan.id == loan_id)
            .with_for_update()
        ).scalar_one_or_none()

        if not loan:
            raise HTTPException(status_code=404, detail="Loan not found")

        if loan.status != "borrowed":
            raise HTTPException(
                status_code=400,
                detail="Book already returned"
            )

        book = db.execute(
            select(models.Book)
            .where(models.Book.id == loan.book_id)
            .with_for_update()
        ).scalar_one()

        book.available_copies += 1
        loan.status = "returned"
        loan.return_date = datetime.utcnow()

        db.add(book)
        db.add(loan)

        db.flush()

        return loan
