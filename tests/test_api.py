from fastapi.testclient import TestClient
from app.main import app, serialize_product


def test_health_endpoint():
    client = TestClient(app)
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_margin_and_low_stock_calculation():
    prod = serialize_product(
        {
            "sku": "MON-27",
            "nombre": "Monitor IPS 27 Pulgadas",
            "categoria": "Hardware",
            "costo_usd": 140.0,
            "precio_usd": 200.0,
            "stock": 2,
            "stock_minimo": 3,
        }
    )
    assert prod.margen_porcentaje == 30.0
    assert prod.alerta_bajo_stock is True
