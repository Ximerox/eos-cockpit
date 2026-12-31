"""Build mock.json for the panel preview from a running EOS (read only). Usage: make_mock.py <eos url>"""
import importlib.util, json, math, pathlib, sys, urllib.parse, urllib.request
from datetime import datetime, timedelta

root = pathlib.Path(__file__).parent.parent.parent
spec = importlib.util.spec_from_file_location("plan", root / "custom_components/eos_cockpit/plan.py")
plan = importlib.util.module_from_spec(spec); sys.modules["plan"] = plan; spec.loader.exec_module(plan)
url = sys.argv[1].rstrip("/")
get = lambda path: json.load(urllib.request.urlopen(url + path, timeout=30))
p, s = get("/v1/energy-management/plan"), get("/v1/energy-management/optimization/solution")
now = datetime.now().astimezone()
start = now.replace(hour=0, minute=0, second=0, microsecond=0)
keys = ("elecprice_marketprice_kwh", "pvforecast_ac_power", "loadforecast_power_w")
query = urllib.parse.urlencode([("keys", k) for k in keys] + [("start_datetime", start.isoformat()),
                               ("end_datetime", (start + timedelta(days=2)).isoformat()), ("interval", "15 minutes")])
rows = get("/v1/prediction/dataframe?" + query)["data"]
forecast = [{"t": t, "price": r[keys[0]], "pv_w": r[keys[1]], "load_w": r[keys[2]]} for t, r in sorted(rows.items())]
c = plan.current_command(p, "battery1", now, 11000, 11000, timedelta(minutes=30))
command = {k: (v.isoformat() if isinstance(v, datetime) else v) for k, v in c.__dict__.items()}
# Invented measurements for the preview only: forecast with noise.
hist = {"sensor.pv": [], "sensor.load": [], "sensor.soc": []}
soc, t, i = 62.0, start, 0
while t < now:
    f = forecast[min(len(forecast) - 1, i // 3)]
    pv = max(0.0, (f["pv_w"] or 0) * (0.8 + 0.25 * math.sin(i / 5)))
    load = max(120.0, (f["load_w"] or 0) * (1 + 0.35 * math.sin(i / 3.1)))
    soc = max(20.0, min(100.0, soc + (pv - load) / 40400 * 100 / 12))
    for key, value in (("sensor.pv", pv), ("sensor.load", load), ("sensor.soc", soc)):
        hist[key].append({"start": int(t.timestamp() * 1000), "mean": round(value, 1)})
    t += timedelta(minutes=5); i += 1
data = {"ready": True, "problems": [], "command": command, "generated_at": p["generated_at"], "control": True, "dry_run": True,
        "driver": "script", "last_action": "dry run: normal  (plan)", "last_action_at": now.isoformat(),
        "series": plan.series(s, "battery1"), "forecast": forecast, "costs": s["total_costs_amt"], "revenues": s["total_revenues_amt"],
        "battery": {"capacity_kwh": 40.4, "min_soc": 20, "max_soc": 100, "max_charge_w": 11000, "max_discharge_w": 11000},
        "entities": {"soc": "sensor.soc", "pv": "sensor.pv", "load": "sensor.load", "grid": "sensor.grid", "battery": "sensor.bat",
                     "control": "switch.control", "dry_run": "switch.dry"},
        "signs": {"grid_import_positive": True, "battery_charge_positive": True}, "entry_id": "x"}
json.dump({"data": data, "stats": hist, "soc": round(soc)}, open(pathlib.Path(__file__).parent / "mock.json", "w"))
print("rows", len(data["series"]), len(forecast), "mode", command["mode"])
