import numpy as np
import random
from sklearn.ensemble import RandomForestRegressor

# ============================================================
# TRAIN MODEL (Called once at startup)
# ============================================================
def train_model():
    """
    Train a Random Forest Regressor on synthetic historical waste data.
    Features: hours_since_collection, area_type_code, day_of_week, base_fill
    Target: fill_level
    """
    np.random.seed(42)
    n = 500

    # Simulate realistic training data
    hours = np.random.randint(1, 72, n)
    area_type = np.random.randint(0, 4, n)   # 0=residential 1=market 2=hospital 3=park
    day = np.random.randint(0, 7, n)
    base_fill = np.random.randint(10, 40, n)

    # Fill level depends on:
    # - More hours = more fill
    # - Market areas fill faster
    # - Weekend = more fill
    fill = (
        base_fill
        + hours * (1.2 + area_type * 0.4)
        + (day >= 5) * 10               # weekend boost
        + np.random.normal(0, 5, n)     # noise
    ).clip(5, 100).astype(int)

    X = np.column_stack([hours, area_type, day, base_fill])
    y = fill

    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X, y)

    print("[ML] Random Forest model trained successfully.")
    return model


AREA_TYPE_MAP = {
    "market": 1,
    "residential": 0,
    "hospital": 2,
    "park": 3
}

def predict_fill(model, hours_since, area_type_str, day_of_week, base_fill=20):
    area_code = AREA_TYPE_MAP.get(area_type_str, 0)
    X = np.array([[hours_since, area_code, day_of_week, base_fill]])
    prediction = model.predict(X)[0]
    return int(np.clip(prediction, 0, 100))