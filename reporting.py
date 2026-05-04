from sqlalchemy.orm import Session
import models
from datetime import datetime, timedelta
from typing import Dict, List, Any


# =====================================================
# 🔧 COMMON HELPER FUNCTION
# =====================================================
def _calculate_metrics(checks: List[models.HealthCheck]) -> Dict[str, Any]:
    """
    Shared logic for uptime + response calculations
    """

    total = len(checks)

    if total == 0:
        return {
            "uptime_percentage": 0,
            "average_response_time": 0,
            "total_checks": 0,
            "error_count": 0
        }

    up_count = len([c for c in checks if c.is_up])
    error_count = total - up_count

    avg_response = sum(c.response_time for c in checks) / total

    uptime_percentage = (up_count / total) * 100

    return {
        "uptime_percentage": round(uptime_percentage, 2),
        "average_response_time": round(avg_response, 3),
        "total_checks": total,
        "error_count": error_count
    }


# =====================================================
# 📅 DAILY REPORT
# =====================================================
def generate_daily_report(service_name: str, db: Session):

    start_time = datetime.utcnow() - timedelta(days=1)

    checks = db.query(models.HealthCheck).filter(
        models.HealthCheck.service_name == service_name,
        models.HealthCheck.timestamp >= start_time
    ).all()

    metrics = _calculate_metrics(checks)

    return {
        "service": service_name,
        "report_type": "DAILY",
        "date_range": {
            "from": str(start_time),
            "to": str(datetime.utcnow())
        },
        **metrics
    }


# =====================================================
# 📆 WEEKLY REPORT
# =====================================================
def generate_weekly_report(service_name: str, db: Session):

    start_time = datetime.utcnow() - timedelta(days=7)

    checks = db.query(models.HealthCheck).filter(
        models.HealthCheck.service_name == service_name,
        models.HealthCheck.timestamp >= start_time
    ).all()

    metrics = _calculate_metrics(checks)

    return {
        "service": service_name,
        "report_type": "WEEKLY",
        "date_range": {
            "from": str(start_time),
            "to": str(datetime.utcnow())
        },
        **metrics
    }


# =====================================================
# 📊 SERVICE COMPARISON REPORT
# =====================================================
def compare_services(db: Session):

    services = db.query(models.Service).all()

    report = []

    for service in services:

        checks = db.query(models.HealthCheck).filter(
            models.HealthCheck.service_name == service.name
        ).all()

        metrics = _calculate_metrics(checks)

        report.append({
            "service": service.name,
            "url": service.url,
            **metrics
        })

    # Sort by best uptime (DevOps-style ranking)
    report.sort(key=lambda x: x["uptime_percentage"], reverse=True)

    return {
        "total_services": len(report),
        "ranking": report
    }