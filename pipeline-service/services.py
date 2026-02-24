import httpx
from database import SessionLocal
from models import Customer

MOCK_URL = "http://mock-server:5000/api/customers"

def ingest_customers():
    r = httpx.get(MOCK_URL, timeout=10)
    r.raise_for_status()
    customers = r.json()
    db = SessionLocal()
    for c in customers:
        obj = db.get(Customer, c['id'])
        if not obj:
            obj = Customer(id=c['id'], name=c['name'], email=c['email'])
            db.add(obj)
    db.commit()
    db.close()
    return len(customers)