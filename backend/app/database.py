from datetime import datetime
import enum
import sys

from sqlalchemy import Column, DateTime, Enum, Float, Integer, String, Text, ForeignKey, create_engine, Boolean
from sqlalchemy.orm import DeclarativeBase, sessionmaker, relationship
from sqlalchemy.exc import OperationalError

from app.config import settings

# Fallback to SQLite if psycopg2 is not installed or when settings dictate sqlite
db_url = settings.database_url
try:
    import psycopg2
except ImportError:
    # If postgresql is specified but driver is missing, fallback to sqlite
    if db_url.startswith("postgresql"):
        db_url = "sqlite:///./truthscan.db"

if db_url.startswith("sqlite"):
    engine = create_engine(db_url, connect_args={"check_same_thread": False})
else:
    engine = create_engine(db_url, pool_pre_ping=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


class RiskLevel(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class FileCategory(str, enum.Enum):
    image = "image"
    video = "video"
    document = "document"
    audio = "audio"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    plan = Column(String(50), default="starter")
    scans_used = Column(Integer, default=0)
    scans_limit = Column(Integer, default=50)
    created_at = Column(DateTime, default=datetime.utcnow)

    scans = relationship("Scan", back_populates="user", cascade="all, delete-orphan")


class Scan(Base):
    __tablename__ = "scans"

    id = Column(String(64), primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    file_name = Column(String(512), nullable=False)
    file_type = Column(Enum(FileCategory), nullable=False)
    mime_type = Column(String(128))
    real_probability = Column(Float, nullable=False)
    ai_probability = Column(Float, nullable=False)
    confidence = Column(Float, nullable=False)
    category = Column(String(255))
    explanation = Column(Text)
    risk_level = Column(Enum(RiskLevel), nullable=False)
    details = Column(Text)  # stores details as JSON string
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="scans")
    report = relationship("Report", back_populates="scan", uselist=False, cascade="all, delete-orphan")


class Report(Base):
    __tablename__ = "reports"

    id = Column(String(64), primary_key=True, index=True)
    scan_id = Column(String(64), ForeignKey("scans.id", ondelete="CASCADE"), nullable=False)
    analysis_result = Column(Text, nullable=False)  # stores detailed findings/analysis as JSON string
    pdf_url = Column(String(512), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    scan = relationship("Scan", back_populates="report")


class TrainingSample(Base):
    __tablename__ = "training_samples"

    id = Column(Integer, primary_key=True, index=True)
    file_name = Column(String(512), nullable=False)
    file_category = Column(Enum(FileCategory), nullable=False)
    label = Column(String(50), nullable=False)  # "real" or "ai"
    created_at = Column(DateTime, default=datetime.utcnow)


class ApiKey(Base):
    __tablename__ = "api_keys"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    key_value = Column(String(255), unique=True, index=True, nullable=False)
    name = Column(String(100), default="Default Key")
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)


class UserSettings(Base):
    __tablename__ = "user_settings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    instant_deletion = Column(Boolean, default=False)
    encrypted_storage = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    global engine, SessionLocal
    try:
        Base.metadata.create_all(bind=engine)
    except OperationalError as e:
        if not engine.url.drivername.startswith("sqlite"):
            print(f"Warning: Failed to connect to database at {engine.url}. Falling back to SQLite local database.")
            fallback_engine = create_engine("sqlite:///./truthscan.db", connect_args={"check_same_thread": False})
            engine = fallback_engine
            SessionLocal.configure(bind=engine)
            Base.metadata.create_all(bind=engine)
        else:
            raise e
