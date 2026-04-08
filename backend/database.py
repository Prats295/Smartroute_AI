# database.py
# In-memory database simulation.
# Replace with PostgreSQL + SQLAlchemy in production.

USERS = [
    {
        "id": 1,
        "name": "Admin - Amravati Municipal",
        "email": "admin@smartroute.in",
        "password": "admin123",
        "role": "admin",
        "zone": "ALL"
    },
    {
        "id": 2,
        "name": "Driver Rajesh Kumar",
        "email": "driver1@smartroute.in",
        "password": "driver123",
        "role": "driver",
        "zone": "North"
    },
    {
        "id": 3,
        "name": "Driver Sunil Patil",
        "email": "driver2@smartroute.in",
        "password": "driver456",
        "role": "driver",
        "zone": "South"
    },
    {
        "id": 4,
        "name": "Driver Anil Deshmukh",
        "email": "driver3@smartroute.in",
        "password": "driver789",
        "role": "driver",
        "zone": "East"
    }
]

BINS = [
    {"bin_id": 1,  "lat": 20.9374, "lng": 77.7796, "area": "Rajkamal Square",   "zone": "North", "type": "market"},
    {"bin_id": 2,  "lat": 20.9310, "lng": 77.7750, "area": "Camp Area",          "zone": "South", "type": "residential"},
    {"bin_id": 3,  "lat": 20.9432, "lng": 77.7890, "area": "Badnera Road",       "zone": "North", "type": "market"},
    {"bin_id": 4,  "lat": 20.9285, "lng": 77.7815, "area": "Ambadevi",           "zone": "South", "type": "residential"},
    {"bin_id": 5,  "lat": 20.9500, "lng": 77.7720, "area": "Rathi Nagar",        "zone": "North", "type": "residential"},
    {"bin_id": 6,  "lat": 20.9398, "lng": 77.7680, "area": "Irwin Hospital",     "zone": "East",  "type": "hospital"},
    {"bin_id": 7,  "lat": 20.9455, "lng": 77.7830, "area": "Sai Nagar",          "zone": "North", "type": "residential"},
    {"bin_id": 8,  "lat": 20.9335, "lng": 77.7900, "area": "Dastur Nagar",       "zone": "East",  "type": "residential"},
    {"bin_id": 9,  "lat": 20.9515, "lng": 77.7855, "area": "Morshi Road",        "zone": "North", "type": "market"},
    {"bin_id": 10, "lat": 20.9240, "lng": 77.7700, "area": "Sharda Nagar",       "zone": "South", "type": "residential"},
    {"bin_id": 11, "lat": 20.9360, "lng": 77.7940, "area": "Jaistambh Square",   "zone": "East",  "type": "market"},
    {"bin_id": 12, "lat": 20.9420, "lng": 77.7760, "area": "Cotton Market",      "zone": "North", "type": "market"},
    {"bin_id": 13, "lat": 20.9270, "lng": 77.7850, "area": "Paratwada Naka",     "zone": "South", "type": "residential"},
    {"bin_id": 14, "lat": 20.9480, "lng": 77.7780, "area": "Tapadia Ground",     "zone": "North", "type": "park"},
    {"bin_id": 15, "lat": 20.9300, "lng": 77.7650, "area": "Subhash Colony",     "zone": "South", "type": "residential"}
]

DRIVERS = [
    {"id": 2, "name": "Rajesh Kumar",  "zone": "North", "email": "driver1@smartroute.in", "truck": "MH-28-AB-1234"},
    {"id": 3, "name": "Sunil Patil",   "zone": "South", "email": "driver2@smartroute.in", "truck": "MH-28-CD-5678"},
    {"id": 4, "name": "Anil Deshmukh", "zone": "East",  "email": "driver3@smartroute.in", "truck": "MH-28-EF-9012"},
]


def get_users():
    return USERS


def get_bins_db():
    return BINS


def get_drivers():
    return DRIVERS