import pytest
from sqlalchemy.orm import Session

from app import crud, models, schemas


def test_create_user(db: Session):
    user = crud.create_user(
        db,
        schemas.UserCreate(name="Unit User", email="unit@test.com"),
    )
    assert user.id is not None
    assert user.email == "unit@test.com"


def test_create_book(db: Session):
    book = crud.create_book(
        db,
        schemas.BookCreate(
            title="Unit Book",
            author="Tester",
            isbn="9999999999",
            publication_year=2024,
            total_copies=2,
        ),
    )
    assert book.id is not None
    assert book.available_copies == 2


def test_borrow_book_success(db: Session):
    user = crud.create_user(
        db,
        schemas.UserCreate(name="Borrower", email="borrow@test.com"),
    )
    book = crud.create_book(
        db,
        schemas.BookCreate(
            title="Borrowable",
            author="Author",
            isbn="8888888888",
            publication_year=2023,
            total_copies=1,
        ),
    )

    loan = crud.borrow_book(db, book.id, user.id)

    db.refresh(book)
    assert loan.status == "borrowed"
    assert book.available_copies == 0


def test_borrow_book_no_copies(db: Session):
    user = crud.create_user(
        db,
        schemas.UserCreate(name="Fail User", email="fail@test.com"),
    )
    book = crud.create_book(
        db,
        schemas.BookCreate(
            title="Unavailable",
            author="Author",
            isbn="7777777777",
            publication_year=2023,
            total_copies=1,
        ),
    )

    # First borrow succeeds
    crud.borrow_book(db, book.id, user.id)

    # Second borrow should fail
    with pytest.raises(Exception):
        crud.borrow_book(db, book.id, user.id)


def test_return_book_success(db: Session):
    user = crud.create_user(
        db,
        schemas.UserCreate(name="Returner", email="return@test.com"),
    )
    book = crud.create_book(
        db,
        schemas.BookCreate(
            title="Returnable",
            author="Author",
            isbn="6666666666",
            publication_year=2022,
            total_copies=1,
        ),
    )

    loan = crud.borrow_book(db, book.id, user.id)
    returned = crud.return_book(db, loan.id)

    db.refresh(book)
    assert returned.status == "returned"
    assert book.available_copies == 1


def test_return_already_returned_loan(db: Session):
    user = crud.create_user(
        db,
        schemas.UserCreate(name="Double Return", email="double@test.com"),
    )
    book = crud.create_book(
        db,
        schemas.BookCreate(
            title="Double",
            author="Author",
            isbn="5555555555",
            publication_year=2021,
            total_copies=1,
        ),
    )

    loan = crud.borrow_book(db, book.id, user.id)
    crud.return_book(db, loan.id)

    with pytest.raises(Exception):
        crud.return_book(db, loan.id)
