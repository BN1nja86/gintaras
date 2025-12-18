from sqlalchemy import Column, Integer, BigInteger, String, DateTime
from .base import Base
from datetime import datetime


class Broker(Base):
    __tablename__ = "broker"
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, autoincrement=False)
    username = Column(String, nullable=True)
    first_name = Column(String, nullable=True)
    last_name = Column(String, nullable=True)
    date_joined = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<User {self.username}>"
    
class Client(Base):
    __tablename__ = "client"
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, autoincrement=False)
    client_fio = Column(String, nullable=True)
    client_phone = Column(String, nullable=True)
    
