import json
import pandas as pd
from datetime import datetime
from zoneinfo import ZoneInfo  # stdlib in Python 3.9+

# --- paths (change these for your machine) ---
TEMPLATE_CSV = "viaduct/viaduct_import_template.csv"
INPUT_JSON   = "viaduct/travelynx_export.json"
OUTPUT_CSV   = "viaduct/viaduct_import_from_travelynx_json.csv"

# --- helpers ---
def epoch_to_date_time(e):
    """Return (YYYY-MM-DD, HH:MM) in Europe/Berlin, or ('','') if missing/invalid."""
    if e is None or e == "":
        return "", ""
    try:
        ts = float(e)
    except Exception:
        return "", ""
    tz = ZoneInfo("Europe/Berlin")
    dt = datetime.fromtimestamp(ts, tz)
    return dt.strftime("%Y-%m-%d"), dt.strftime("%H:%M")

def calc_delay_and_early(sched_ts, real_ts):
    """
    Given scheduled and real arrival timestamps (epoch seconds),
    return (delay_minutes_clamped_nonnegative, early_arrival_minutes) as strings.
    If any timestamp is missing/invalid -> ('','').
    """
    try:
        sched = float(sched_ts) if sched_ts not in (None, "") else None
        real = float(real_ts) if real_ts not in (None, "") else None
    except Exception:
        return "", ""
    if sched is None or real is None:
        return "", ""
    delta_min = round((real - sched) / 60.0)
    if delta_min < 0:
        return "0", str(int(abs(delta_min)))   # early: delay=0, early_arrival=abs(minutes)
    else:
        return str(int(delta_min)), ""          # late/on-time: delay=minutes, early_arrival empty

# --- load template and json ---
template_df = pd.read_csv(TEMPLATE_CSV)
template_columns = list(template_df.columns)

with open(INPUT_JSON, "r", encoding="utf-8") as f:
    data = json.load(f)

journeys = data.get("journeys", [])
rows = []

for j in journeys:
    # start with all template columns empty
    row = {col: "" for col in template_columns}

    # Add a fixed note to each row
    row["notes"] = "Converted from Travelynx JSON export"

    # --- mappings based on our schema ---
    # stations
    if j.get("dep_name"):
        row["from_station_name"] = j["dep_name"]
    if j.get("arr_name"):
        row["to_station_name"] = j["arr_name"]

    # scheduled times -> dates/times
    dep_date, dep_time = epoch_to_date_time(j.get("sched_dep_ts"))
    arr_date, arr_time = epoch_to_date_time(j.get("sched_arr_ts"))
    if dep_date: row["departure_date"] = dep_date
    if dep_time: row["departure_time"] = dep_time
    if arr_date: row["arrival_date"] = arr_date
    if arr_time: row["arrival_time"] = arr_time

    # train mappings
    if j.get("train_no"):
        row["train_code"] = j["train_no"]
    if j.get("train_line"):
        row["line_number"] = j["train_line"]

    # delay / early_arrival from scheduled vs real arrival
    delay_val, early_val = calc_delay_and_early(j.get("sched_arr_ts"), j.get("real_arr_ts"))
    if delay_val != "": row["delay"] = delay_val
    if early_val != "": row["early_arrival"] = early_val

    rows.append(row)

# --- write out with the exact template column order ---
out_df = pd.DataFrame(rows, columns=template_columns)
out_df.to_csv(OUTPUT_CSV, index=False)

print(f"Done. Wrote {len(out_df)} rows to {OUTPUT_CSV}")
