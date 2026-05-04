from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from datetime import datetime
from database import Base


# -----------------------------
# 1. SERVICES TABLE
# -----------------------------
class Service(Base):
    __tablename__ = "services"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    url = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


# -----------------------------
# 2. HEALTH CHECK LOGS
# -----------------------------
class HealthCheck(Base):
    __tablename__ = "health_checks"

    id = Column(Integer, primary_key=True, index=True)
    service_name = Column(String, nullable=False)

    status_code = Column(Integer)          # HTTP response code
    response_time = Column(Float)          # in seconds
    is_up = Column(Boolean, default=True)  # UP or DOWN

    timestamp = Column(DateTime, default=datetime.utcnow)


# -----------------------------
# 3. ERROR / EVENT LOGS
# -----------------------------
class Log(Base):
    __tablename__ = "logs"

    id = Column(Integer, primary_key=True, index=True)

    service_name = Column(String, nullable=False)
    message = Column(String, nullable=False)
    severity = Column(String)  # INFO / WARNING / ERROR

    timestamp = Column(DateTime, default=datetime.utcnow)


# -----------------------------
# 4. ALERTS TABLE (NEW - IMPORTANT)
# -----------------------------
class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)

    service_name = Column(String, nullable=False)
    alert_type = Column(String)   # DOWN / SLOW_RESPONSE / HIGH_ERROR_RATE

    message = Column(String)
    severity = Column(String)     # LOW / MEDIUM / HIGH

    triggered_at = Column(DateTime, default=datetime.utcnow)