BOOK_FORM = {
    "title": "1984",
    "author": "George Orwell",
    "description": "Dystopian classic",
}


def create_book(client, **overrides):
    response = client.post("/books", data={**BOOK_FORM, **overrides})
    assert response.status_code == 303
    assert response.headers["location"] == "/books"
    listing = client.get("/books")
    return listing


def test_create_book_redirects_to_list(client):
    listing = create_book(client)
    assert listing.status_code == 200
    assert "1984" in listing.text


def test_list_books(client):
    create_book(client)
    create_book(client, title="Animal Farm")
    response = client.get("/books")
    assert response.status_code == 200
    assert "1984" in response.text
    assert "Animal Farm" in response.text


def test_read_book_details(client):
    create_book(client)
    response = client.get("/books/1")
    assert response.status_code == 200
    assert "1984" in response.text
    assert "George Orwell" in response.text


def test_read_missing_book_returns_404(client):
    response = client.get("/books/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Book not found"


def test_update_book_form_renders(client):
    create_book(client)
    response = client.get("/books/1/update")
    assert response.status_code == 200
    assert "1984" in response.text


def test_update_book_redirects_to_details(client):
    create_book(client)
    response = client.post(
        "/books/1/update",
        data={
            "title": "Nineteen Eighty-Four",
            "author": "Orwell",
            "description": "Updated",
        },
    )
    assert response.status_code == 303
    assert response.headers["location"] == "/books/1"

    details = client.get("/books/1")
    assert "Nineteen Eighty-Four" in details.text
    assert "Updated" in details.text


def test_delete_book(client):
    create_book(client)
    response = client.get("/books/1/delete")
    assert response.status_code == 200

    assert client.get("/books/1").status_code == 404
    listing = client.get("/books")
    assert "1984" not in listing.text
