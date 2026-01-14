# API Tests

def test_create_user(client):
    response = client.post(
        "/users/",
        json={"name": "Test User", "email": "test@example.com"},
    )
    assert response.status_code == 201
    assert response.json()["email"] == "test@example.com"


def test_create_book(client):
    response = client.post(
        "/books/",
        json={
            "title": "Test Book",
            "author": "Tester",
            "isbn": "1234567890",
            "publication_year": 2024,
            "total_copies": 1,
        },
    )
    assert response.status_code == 201
    assert response.json()["available_copies"] == 1


def test_borrow_book_success(client):
    response = client.post(
        "/books/1/borrow",
        json={"user_id": 1},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "borrowed"


def test_borrow_book_no_copies(client):
    response = client.post(
        "/books/1/borrow",
        json={"user_id": 1},
    )
    assert response.status_code == 412


def test_return_book(client):
    response = client.post("/loans/1/return")
    assert response.status_code == 200
    assert response.json()["status"] == "returned"
