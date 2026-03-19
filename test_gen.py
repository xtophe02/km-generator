import sys, os
os.chdir("/app")
sys.path.insert(0, "/app")

from utils.generator import TripGenerator
from datetime import datetime

tests = [
    ("DESALLE Loic", 738),
    ("VESELSKA Yuliya", 873),
    ("PAVEL Aurel-Razvan", 1962),
    ("KEMAYOU Joseph", 3286),
    ("TAHSILI Payam", 6500),
]

office = "Brussels"
table = "SiteCodes"

for name, target in tests:
    try:
        gen = TripGenerator(
            office_address=office,
            target_kilometers=target,
            table_name=table,
        )
        trips = gen.generate_trips(start_date=datetime(2026, 1, 1))
        total = sum(t["total_distance"] for t in trips)
        match = "EXACT" if abs(total - target) < 0.01 else f"OFF by {total - target:+.2f}"
        
        bad_legs = 0
        for t in trips:
            for s in t["sites"]:
                if s["distance"] < 1:
                    bad_legs += 1
        
        print(f"{name} | target={target} | total={total:.2f} | trips={len(trips)} | {match} | bad_legs={bad_legs}")
        
        last = trips[-1]
        print(f"  Last trip: out={last[chr(39)+chr(39).join([])+sites][0][distance]:.2f} ret={last[return_distance]:.2f} tot={last[total_distance]:.2f}")
    except Exception as e:
        print(f"{name} | ERROR: {e}")
    print()
