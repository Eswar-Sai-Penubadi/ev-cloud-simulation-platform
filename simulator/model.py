"""Small deterministic longitudinal EV model for platform demonstrations."""
import math

G, RHO, CD, AREA, CRR = 9.81, 1.2, 0.29, 2.2, 0.012
ETA_DRIVE, ETA_REGEN = 0.90, 0.60
V_NOM, R_INT, THERMAL_C, COOL_H = 360.0, 0.08, 40000.0, 25.0


def speed_profile(kind: str, t: int) -> float:
    if kind == "highway":
        return (95 + 15 * math.sin(t / 120.0)) / 3.6
    return max(0.0, (30 + 28 * math.sin(t / 40.0)) / 3.6)


def run_simulation(sc: dict) -> dict:
    duration = int(sc.get("duration_s", 1800))
    if not 1 <= duration <= 7200:
        raise ValueError("duration_s must be between 1 and 7200")
    mass = float(sc.get("mass_kg", 1500)) + float(sc.get("payload_kg", 0))
    slope = math.radians(float(sc.get("slope_deg", 0)))
    ambient = float(sc.get("ambient_c", 25))
    capacity_wh = float(sc.get("battery_kwh", 40)) * 1000
    fault = sc.get("fault", "none")
    resistance = R_INT * (1.3 if fault == "cell_imbalance" else 1.0)
    cooling = COOL_H * (0.3 if fault == "poor_cooling" else 1.0)
    soc, temp, previous_speed, distance = 1.0, ambient, 0.0, 0.0
    series = []
    for t in range(duration):
        speed = speed_profile(sc.get("profile", "city"), t)
        acceleration = speed - previous_speed
        previous_speed = speed
        force = (mass * acceleration + 0.5 * RHO * CD * AREA * speed**2
                 + CRR * mass * G * math.cos(slope) + mass * G * math.sin(slope))
        wheel_power = force * speed
        battery_power = wheel_power / ETA_DRIVE if wheel_power > 0 else wheel_power * ETA_REGEN
        voltage = V_NOM * (0.88 + 0.12 * soc)
        current = battery_power / voltage
        voltage -= current * resistance
        soc = min(1.0, max(0.0, soc - battery_power / 3600 / capacity_wh))
        temp += ((current * current * resistance) - cooling * (temp - ambient)) / THERMAL_C
        distance += speed / 1000
        reported_soc = soc + (0.0002 * t if fault == "sensor_drift" else 0)
        series.append({"t": t, "speed_kph": round(speed * 3.6, 2),
                       "power_kw": round(battery_power / 1000, 3),
                       "soc": round(reported_soc, 5), "voltage": round(voltage, 2),
                       "temp_c": round(temp, 3)})
    return {"scenario": sc, "distance_km": round(distance, 3), "series": series}
