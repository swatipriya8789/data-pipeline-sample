from fastapi import FastAPI, HTTPException
from services import ingest_customers
from database import engine, Base
from models import Customer
from database import SessionLocal

app = FastAPI()

# create tables on startup (simple approach)
Base.metadata.create_all(bind=engine)

@app.get('/api/health')
def health():
    return {"status":"ok"}

@app.post('/api/ingest')
def ingest():
    try:
        count = ingest_customers()
        return {"ingested": count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get('/api/customers')
def list_customers():
    db = SessionLocal()
    rows = db.query(Customer).limit(100).all()
    db.close()
    return rows