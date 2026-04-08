import random
import datetime
from database import get_bins_db
from services.ml_service import predict_fill

def generate_predictions(model):
    """
    Generate AI-based fill predictions for all bins using Random Forest model.
    """
    bins = get_bins_db()
    predictions = []

    day_of_week = datetime.datetime.now().weekday()

    for b in bins:
        hours_since = random.randint(4, 48)
        area_type = b.get("type", "residential")
        base_fill = random.randint(10, 35)

        fill = predict_fill(model, hours_since, area_type, day_of_week, base_fill)
        urgency = "HIGH" if fill >= 75 else ("MEDIUM" if fill >= 50 else "NORMAL")

        predictions.append({
            "bin_id": b["bin_id"],
            "lat": b["lat"],
            "lng": b["lng"],
            "area": b["area"],
            "zone": b["zone"],
            "type": b["type"],
            "predicted_fill": fill,
            "urgency": urgency,
            "hours_since_collection": hours_since,
            "waste_volume": int(fill * 0.8),   # estimated kg
            "collected": False
        })

    return predictions