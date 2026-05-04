import models
from sqlalchemy.orm import Session


# -----------------------------
# ALERT RULES (CONFIGURABLE)
# -----------------------------
RESPONSE_TIME_THRESHOLD = 2.0  # seconds
DOWN_STATUS_CODE = 0


def generate_alert(service_name: str, alert_type: str, message: str, severity: str, db: Session):
    """
    Stores alert in database
    """

    alert = models.Alert(
        service_name=service_name,
        alert_type=alert_type,
        message=message,
        severity=severity
    )

    db.add(alert)
    db.commit()
    db.refresh(alert)

    return alert


def evaluate_health_and_alert(result: dict, db: Session):
    """
    Takes health check result and triggers alerts if needed
    """

    service_name = result.get("service")
    status = result.get("status")
    response_time = result.get("response_time", 0)
    status_code = result.get("status_code", 0)

    # -----------------------------
    # CASE 1: SERVICE DOWN
    # -----------------------------
    if status == "DOWN" or status_code == DOWN_STATUS_CODE:
        return generate_alert(
            service_name,
            "DOWN",
            "Service is DOWN or unreachable",
            "HIGH",
            db
        )

    # -----------------------------
    # CASE 2: SLOW RESPONSE
    # -----------------------------
    if response_time > RESPONSE_TIME_THRESHOLD:
        return generate_alert(
            service_name,
            "SLOW_RESPONSE",
            f"Response time too high: {response_time}s",
            "MEDIUM",
            db
        )

    return None