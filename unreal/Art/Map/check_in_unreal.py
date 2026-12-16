"""Check horizontal geometry with an in-memory linear Unreal spline. Run via Test-Route.ps1."""
import csv
import json
import math
import os
from pathlib import Path
import unreal


root = Path(os.environ["TAJRISH_PLAN_DIR"])
with (root / "Valiasr-200m.csv").open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
assert rows and rows[0]["osm_node_id"] == "26817301"
points = [unreal.Vector(float(r["ue_x_north_cm"]), float(r["ue_y_east_cm"]), 0) for r in rows]
local = unreal.SplineCoordinateSpace.LOCAL
spline = unreal.SplineComponent()
spline.clear_spline_points(False)
for i, (point, row) in enumerate(zip(points, rows)):
    assert abs(point.x - 100 * float(row["north_m"])) < .001
    assert abs(point.y - 100 * float(row["east_m"])) < .001
    spline.add_spline_point(point, local, False)
    spline.set_spline_point_type(i, unreal.SplinePointType.LINEAR, False)
spline.set_closed_loop(False, False)
spline.update_spline()
length = spline.get_spline_length()
assert abs(length - 20000) < .1, length
errors = []
for i, r in enumerate(rows):
    expected = float(r["chainage_m"]) * 100
    actual = spline.get_distance_along_spline_at_spline_point(i)
    errors.append(abs(actual - expected))
assert max(errors) < .1, errors
end = spline.get_location_at_distance_along_spline(length, local)
azimuth = math.degrees(math.atan2(end.y, end.x)) % 360
assert 269.13 < azimuth < 269.15
assert abs(end.y + 19809.4533) < .1
result = {
    "status": "pass",
    "test": "Unreal linear spline in local coordinates, horizontal only",
    "unreal": unreal.SystemLibrary.get_engine_version(),
    "points": spline.get_number_of_spline_points(),
    "path_cm": length,
    "max_csv_station_difference_cm": round(max(errors), 6),
    "start_to_end_bearing_deg": round(azimuth, 5),
    "time_at_constant_30_km_h_seconds": round(length * .01 * 3.6 / 30, 5),
    "limitations": "Internal consistency only. No measurement of the physical street, vehicle behaviour, elevation or rendering performance."
}
Path(os.environ['TAJRISH_REPORT']).write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
unreal.log("TAJRISH_ROUTE_PASS " + str(result))
