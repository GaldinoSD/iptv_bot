from sqlalchemy import Column, Integer, String, BigInteger, Text, ForeignKey, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .session import Base
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    telegram_chat_id = Column(BigInteger, unique=True, nullable=False)
    name = Column(String); email = Column(String); cpf = Column(String)
    created_at = Column(DateTime, server_default=func.now())
class Plan(Base):
    __tablename__ = "plans"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    price_cents = Column(Integer, nullable=False)
    duration_days = Column(Integer, nullable=False)
class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    plan_id = Column(Integer, ForeignKey("plans.id"))
    status = Column(String, nullable=False, default="pending")
    gateway = Column(String); gateway_invoice_id = Column(String)
    qr_code = Column(Text); qr_code_base64 = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    paid_at = Column(DateTime); expires_at = Column(DateTime)
    user = relationship("User"); plan = relationship("Plan")
class IPTVAccount(Base):
    __tablename__ = "iptv_accounts"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    username = Column(String, unique=True); password = Column(String)
    m3u_url = Column(Text); portal_url = Column(Text)
    expires_at = Column(DateTime); status = Column(String, default="active")
    user = relationship("User")
