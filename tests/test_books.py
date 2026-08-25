BOOK = {
    "title": "1984",
    "author": "George Orwell",
    "description": "A dystopian novel.",
}

UPDATED_BOOK = {
    "title": "Animal Farm",
    "author": "George Orwell",
    "description": "A satirical allegory.",
}


def create_book(client, data=BOOK):
    return client.post("/books", data=data, follow_redirects=False)


def test_create_book_redirects_and_persists(client):
    response = create_book(client)
    assert response.status_code == 303
    assert response.headers["location"] == "/books"

    response = client.get("/books")
    assert response.status_code == 200
    assert BOOK["title"] in response.text
    assert BOOK["author"] in response.text


def test_list_books_shows_created_books(client):
    create_book(client)
    create_book(client, UPDATED_BOOK)

    response = client.get("/books")
    assert response.status_code == 200
    assert BOOK["title"] in response.text
    assert UPDATED_BOOK["title"] in response.text


def test_view_book_details(client):
    create_book(client)

    response = client.get("/books/1")
    assert response.status_code == 200
    assert BOOK["title"] in response.text
    assert BOOK["author"] in response.text
    assert BOOK["description"] in response.text


def test_update_book(client):
    create_book(client)

    response = client.post("/books/1/update", data=UPDATED_BOOK, follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/books/1"

    response = client.get("/books/1")
    assert response.status_code == 200
    assert UPDATED_BOOK["title"] in response.text
    assert UPDATED_BOOK["description"] in response.text
    assert BOOK["title"] not in response.text


def test_delete_book(client):
    create_book(client)

    response = client.get("/books/1/delete")
    assert response.status_code == 200

    response = client.get("/books/1")
    assert response.status_code == 404

    response = client.get("/books")
    assert response.status_code == 200
    assert BOOK["title"] not in response.text


def test_missing_book_returns_404(client):
    response = client.get("/books/9999")
    assert response.status_code == 404

    response = client.get("/books/9999/update")
    assert response.status_code == 404

    response = client.get("/books/9999/delete")
    assert response.status_code == 404
