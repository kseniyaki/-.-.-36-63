import json


class Trip:
    def __init__(self, data):
        self.__trip_id = data["trip_id"]
        self.driver_name = data["driver_name"]
        self.vehicle_plate = data["vehicle_plate"]
        self.vehicle_type = data["vehicle_type"]
        self.start_location = data["start_location"]
        self.end_location = data["end_location"]
        self.start_datetime = data["start_datetime"]
        self.end_datetime = data["end_datetime"]
        self.distance_km = data["distance_km"]
        self.fuel_liters = data["fuel_liters"]
        self.cargo_kg = data["cargo_kg"]

    def has_cargo(self):
        return self.cargo_kg is not None

    def __str__(self):
        return f"Trip({self.driver_name}, {self.vehicle_plate})"


def load_trips(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            raw_data = json.load(file)
    except FileNotFoundError:
        print("Файл не найден")
        return []
    except json.JSONDecodeError:
        print("Некорректный JSON")
        return []

    trips = []
    for item in raw_data:
        try:
            trips.append(Trip(item))
        except KeyError:
            print("Пропущена запись")
    return trips


def count_by_vehicle_type(trips):
    counts = {}
    for trip in trips:
        vtype = trip.vehicle_type
        if vtype in counts:
            counts[vtype] += 1
        else:
            counts[vtype] = 1
    return counts


def top_driver_by_distance(trips):
    distances = {}
    for trip in trips:
        driver = trip.driver_name
        if driver in distances:
            distances[driver] += trip.distance_km
        else:
            distances[driver] = trip.distance_km

    if not distances:
        return {"driver": None, "total_distance_km": 0.0}

    best_driver = None
    best_distance = 0
    for driver in distances:
        if distances[driver] > best_distance:
            best_distance = distances[driver]
            best_driver = driver
    return {
        "driver": best_driver,
        "total_distance_km": round(best_distance, 2),
    }


def fuel_consumption_per_100km_by_type(trips):
    fuel = {}
    distance = {}
    for trip in trips:
        vtype = trip.vehicle_type
        if vtype in fuel:
            fuel[vtype] += trip.fuel_liters
            distance[vtype] += trip.distance_km
        else:
            fuel[vtype] = trip.fuel_liters
            distance[vtype] = trip.distance_km

    result = {}
    for vtype in fuel:
        if distance[vtype] > 0:
            result[vtype] = round(fuel[vtype] / distance[vtype] * 100, 2)
    return result


def top_vehicles_by_cargo(trips):
    cargo = {}
    for trip in trips:
        if trip.has_cargo():
            plate = trip.vehicle_plate
            if plate in cargo:
                cargo[plate] += trip.cargo_kg
            else:
                cargo[plate] = trip.cargo_kg

    unique_count = len(cargo)

    if not cargo:
        return {"top_vehicles": [], "unique_vehicles_count": 0}

    max_cargo = 0
    for plate in cargo:
        if cargo[plate] > max_cargo:
            max_cargo = cargo[plate]

    top_vehicles = []
    for plate in cargo:
        if cargo[plate] == max_cargo:
            top_vehicles.append({
                "vehicle_plate": plate,
                "total_cargo_kg": round(cargo[plate], 2),
            })

    return {
        "top_vehicles": top_vehicles,
        "unique_vehicles_count": unique_count,
    }


def build_result(trips):
    return {
        "vehicle_type_counts": count_by_vehicle_type(trips),
        "top_driver_by_distance": top_driver_by_distance(trips),
        "fuel_consumption_per_100km_by_type": (
            fuel_consumption_per_100km_by_type(trips)
        ),
        "top_vehicles_by_cargo": top_vehicles_by_cargo(trips),
    }


def save_result(result, file_path):
    try:
        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(result, file, ensure_ascii=False, indent=4)
    except OSError:
        print("Ошибка записи")


# --- Выполнение программы ---

trips = load_trips("V_9_data.json")

if trips:
    result = build_result(trips)
    save_result(result, "result.json")
    print(json.dumps(result, ensure_ascii=False, indent=4))
else:
    print("Нет данных")