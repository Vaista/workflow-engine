from app.worker.celery_app import celery_app


@celery_app.task
def ping(message: str):
    print(f"Background task executed: {message}")

    return {
        "status": "success",
        "message": message
    }