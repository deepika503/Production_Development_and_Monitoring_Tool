from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

import models
import schemas
from database import Base, engine, get_db

# Core modules
from health_checker import check_service_health
from alert_manager import evaluate_health_and_alert

# Reporting system
from reporting import (
    generate_daily_report,
    generate_weekly_report,
    compare_services
)

# -----------------------------
# APP INITIALIZATION
# -----------------------------
app = FastAPI(
    title="Production Monitoring Tool",
    description="DevOps-style Health Monitoring, Alerting & Reporting System",
    version="2.0.0"
)

# Create DB tables
Base.metadata.create_all(bind=engine)


# =====================================================
# ROOT
# =====================================================
@app.get("/")
def home():
    return {
        "message": "🚀 Production Monitoring System Active",
        "modules": [
            "Service Registry",
            "Health Monitoring Engine",
            "Alert System",
            "Reporting Engine"
        ]
    }


# =====================================================
# SERVICE REGISTRY
# =====================================================

@app.post("/services")
def add_service(service: schemas.ServiceCreate, db: Session = Depends(get_db)):

    existing = db.query(models.Service).filter(
        models.Service.name == service.name
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Service already exists")

    new_service = models.Service(
        name=service.name,
        url=service.url,
        is_active=True
    )

    db.add(new_service)
    db.commit()
    db.refresh(new_service)

    return {
        "message": "Service registered successfully",
        "service": new_service
    }


@app.get("/services")
def get_services(db: Session = Depends(get_db)):

    services = db.query(models.Service).all()

    return {
        "total_services": len(services),
        "services": services
    }


@app.get("/services/{service_id}")
def get_service(service_id: int, db: Session = Depends(get_db)):

    service = db.query(models.Service).filter(
        models.Service.id == service_id
    ).first()

    if not service:
        raise HTTPException(status_code=404, detail="Service not found")

    return service


# =====================================================
# HEALTH MONITORING
# =====================================================

@app.get("/check/{service_id}")
def run_health_check(service_id: int, db: Session = Depends(get_db)):

    service = db.query(models.Service).filter(
        models.Service.id == service_id
    ).first()

    if not service:
        raise HTTPException(status_code=404, detail="Service not found")

    # Run health check
    result = check_service_health(service, db)

    # Trigger alert evaluation
    evaluate_health_and_alert(result, db)

    return {
        "message": "Health check completed",
        "result": result
    }


# =====================================================
# REPORTING SYSTEM
# =====================================================

@app.get("/report/daily/{service_name}")
def daily_report(service_name: str, db: Session = Depends(get_db)):

    return generate_daily_report(service_name, db)


@app.get("/report/weekly/{service_name}")
def weekly_report(service_name: str, db: Session = Depends(get_db)):

    return generate_weekly_report(service_name, db)


@app.get("/report/compare")
def compare_all_services(db: Session = Depends(get_db)):

    return compare_services(db)