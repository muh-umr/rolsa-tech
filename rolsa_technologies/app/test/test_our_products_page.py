from app.app import app

def test_our_products_page():
    client = app.test_client()
    response = client.get('/our_products')
    html = response.data.decode("utf-8")
    assert "<title>Our Products</title>" in html
    