"""Real-time ISS tracking client using Open Notify API."""

import requests
from datetime import datetime, timezone

ISS_NOW = "http://api.open-notify.org/iss-now.json"
ASTROS = "http://api.open-notify.org/astros.json"
ISS_PASS = "http://api.open-notify.org/iss-pass.json"


class ISSTracker:
    def __init__(self, timeout=10):
        self.timeout = timeout

    def position(self):
        """Get current ISS position."""
        r = requests.get(ISS_NOW, timeout=self.timeout)
        r.raise_for_status()
        data = r.json()
        pos = data["iss_position"]
        return {
            "latitude": float(pos["latitude"]),
            "longitude": float(pos["longitude"]),
            "timestamp": datetime.fromtimestamp(data["timestamp"], tz=timezone.utc).isoformat(),
        }

    def people_in_space(self):
        """Get list of people currently in space."""
        r = requests.get(ASTROS, timeout=self.timeout)
        r.raise_for_status()
        data = r.json()
        return {
            "number": data["number"],
            "people": data["people"],
        }

    def passes(self, latitude, longitude, altitude=None, n=5):
        """Predict next ISS passes over a location."""
        params = {"lat": latitude, "lon": longitude, "n": n}
        if altitude:
            params["alt"] = altitude
        r = requests.get(ISS_PASS, params=params, timeout=self.timeout)
        r.raise_for_status()
        data = r.json()
        results = []
        for p in data.get("response", []):
            results.append({
                "risetime": datetime.fromtimestamp(p["risetime"], tz=timezone.utc).isoformat(),
                "duration": p["duration"],
            })
        return results


if __name__ == "__main__":
    tracker = ISSTracker()
    pos = tracker.position()
    print(f"ISS Position: {pos['latitude']:.4f}, {pos['longitude']:.4f}")

    people = tracker.people_in_space()
    print(f"\n{people['number']} people in space:")
    for p in people["people"]:
        print(f"  {p['name']} on {p['craft']}")
