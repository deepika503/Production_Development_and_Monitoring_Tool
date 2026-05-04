import requests
import time
import models
from sqlalchemy.orm import Session
from alert_manager import evaluate_health_and_alert


def check_service_health(service, db: Session):

    url = service.url
    service_name = service.name

    try:
        start_time = time.time()
        response = requests.get(url, timeout=5)
        end_time = time.time()

        response_time = round(end_time - start_time, 3)
        is_up = response.status_code == 200

        # Save health check
        health_log = models.HealthCheck(
            service_name=service_name,
            status_code=response.status_code,
            response_time=response_time,
            is_up=is_up
        )

        db.add(health_log)
        db.commit()

        result = {
            "service": service_name,
            "status": "UP" if is_up else "DOWN",
            "status_code": response.status_code,
            "response_time": response_time
        }

        # 🚨 ALERT ENGINE TRIGGER
        evaluate_health_and_alert(result, db)

        return result

    except Exception as e:

        health_log = models.HealthCheck(
            service_name=service_name,
            status_code=0,
            response_time=0,
            is_up=False
        )

        db.add(health_log)
        db.commit()

        result = {
            "service": service_name,
            "status": "DOWN",
            "status_code": 0,
            "response_time": 0,
            "error": str(e)
        }

        # 🚨 ALERT ENGINE TRIGGER
        evaluate_health_and_alert(result, db)

        return result