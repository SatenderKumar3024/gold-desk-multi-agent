"""Print the drill table. Exit with an error if any control behaves differently."""

import sys
from src.drills import exercise

results = exercise()
for r in results:
    mark = "OK  " if r["as_designed"] else "FAIL"
    print(f"{mark} {r['attack']:<42} {r['stopped_by']:<12} {r['detail'][:70]}")
print(f"{sum(r['as_designed'] for r in results)} of {len(results)} as designed")
sys.exit(not all(r["as_designed"] for r in results))
