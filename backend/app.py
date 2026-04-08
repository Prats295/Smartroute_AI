from flask import Flask, jsonify, request, render_template
import webbrowser
from flask_cors import CORS
import jwt
import datetime
from functools import wraps
import os

from services.bin_service import generate_predictions
from services.route_service import generate_route
from services.ml_service import train_model, predict_fill
from database import get_users, get_drivers, get_bins_db

app = Flask(__name__)
CORS(app)

SECRET_KEY = os.environ.get("SECRET_KEY","smartroute_secret_2026")

# ============================================================
# GLOBAL STATE
# ============================================================
ml_model = train_model()
current_predictions = generate_predictions(ml_model)


# ============================================================
# JWT HELPERS
# ============================================================
def create_token(user):
    payload = {
        "id": user["id"],
        "email": user["email"],
        "role": user["role"],
        "zone": user.get("zone", "ALL"),
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=8)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")


def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if not token:
            return jsonify({"error": "Token missing"}), 401
        try:
            data = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            request.user = data
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 401
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if not token:
            return jsonify({"error": "Token missing"}), 401
        try:
            data = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            request.user = data
            if data["role"] != "admin":
                return jsonify({"error": "Admin access required"}), 403
        except Exception:
            return jsonify({"error": "Invalid token"}), 401
        return f(*args, **kwargs)
    return decorated


# ============================================================
# HEALTH CHECK
# ============================================================
@app.route("/")
def home():
    return render_template("dashboard.html")


# ============================================================
# AUTH
# ============================================================
@app.route("/auth/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email", "").strip()
    password = data.get("password", "").strip()

    users = get_users()
    user = next((u for u in users if u["email"] == email and u["password"] == password), None)

    if not user:
        return jsonify({"error": "Invalid credentials"}), 401

    token = create_token(user)
    return jsonify({
        "token": token,
        "role": user["role"],
        "name": user["name"],
        "zone": user.get("zone", "ALL"),
        "message": "Login successful"
    })


# ============================================================
# PREDICTIONS API
# ============================================================
@app.route("/api/predictions", methods=["GET"])
@token_required
def predictions():
    zone = request.args.get("zone", None)
    if zone and zone != "ALL":
        filtered = [p for p in current_predictions if p.get("zone") == zone]
        return jsonify(filtered)
    return jsonify(current_predictions)


# ============================================================
# ROUTES API
# ============================================================
@app.route("/api/routes", methods=["GET"])
@token_required
def routes():
    try:
        zone = request.args.get("zone", None)
        preds = current_predictions
        if zone and zone != "ALL":
            preds = [p for p in current_predictions if p.get("zone") == zone]
        route_data = generate_route(preds)
        return jsonify(route_data)
    except Exception as e:
        return jsonify({"error": "Route generation failed", "details": str(e)}), 500


# ============================================================
# SIMULATE
# ============================================================
@app.route("/api/simulate", methods=["GET"])
@token_required
def simulate():
    global current_predictions
    current_predictions = generate_predictions(ml_model)
    return jsonify({
        "message": "Simulation complete. New 24-hour prediction generated.",
        "data": current_predictions
    })


# ============================================================
# BINS MANAGEMENT (Admin)
# ============================================================
@app.route("/api/bins", methods=["GET"])
@token_required
def get_bins():
    return jsonify(get_bins_db())


@app.route("/api/bins/<int:bin_id>/collected", methods=["PATCH"])
@token_required
def mark_collected(bin_id):
    global current_predictions
    for pred in current_predictions:
        if pred["bin_id"] == bin_id:
            pred["predicted_fill"] = 0
            pred["urgency"] = "NORMAL"
            pred["collected"] = True
    return jsonify({"message": f"Bin {bin_id} marked as collected"})


# ============================================================
# DRIVERS (Admin only)
# ============================================================
@app.route("/api/drivers", methods=["GET"])
@admin_required
def get_drivers_list():
    return jsonify(get_drivers())


# ============================================================
# ANALYTICS
# ============================================================
@app.route("/api/analytics/summary", methods=["GET"])
@token_required
def analytics_summary():
    total = len(current_predictions)
    high_count = len([p for p in current_predictions if p["urgency"] == "HIGH"])
    avg_fill = round(sum(p["predicted_fill"] for p in current_predictions) / total, 1) if total else 0

    route = generate_route(current_predictions)
    improvement = route.get("improvement_percent", 0)
    fuel_saved = route.get("fuel_saved_percent", 0)
    co2_reduced = route.get("co2_reduced_percent", 0)

    return jsonify({
        "total_bins": total,
        "high_priority_bins": high_count,
        "normal_bins": total - high_count,
        "average_fill_percent": avg_fill,
        "optimized_distance_km": route.get("total_distance", 0),
        "baseline_distance_km": route.get("naive_distance", 0),
        "route_improvement_percent": improvement,
        "fuel_saved_percent": fuel_saved,
        "co2_reduced_percent": co2_reduced,
        "estimated_cost_saved_inr": round(improvement * 12, 0),
        "sdg_alignment": ["SDG 11 - Sustainable Cities", "SDG 13 - Climate Action"]
    })


if __name__ == "__main__":
    app.run()