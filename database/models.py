from sqlalchemy import Column, Integer, String, Float
from database.db import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    unit = Column(String(30), nullable=False)
    buy_price = Column(Float, default=0)
    sell_price = Column(Float, default=0)
    quantity = Column(Float, default=0)