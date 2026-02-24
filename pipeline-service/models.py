from sqlalchemy import Column, String, Integer
from database import Base

class Customer(Base):
    __tablename__ = 'customers'
    id = Column(String, primary_key=True, index=True)
    name = Column(String)
    email = Column(String, unique=True, index=True)