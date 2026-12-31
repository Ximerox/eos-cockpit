"""Translate the settings of the dialog into the configuration of EOS, and back.

No Home Assistant imports. plan_writes returns only what differs from the configuration EOS
has, so a second run writes nothing.
"""

from __future__ import annotations

K_LAT, K_LON = "latitude", "longitude"
K_PLANES, K_PV_PROVIDER = "planes", "pv_provider"
K_PRICE, K_TOKEN, K_FIXED_CT = "price_provider", "tibber_token", "fixed_price_ct"
K_FEED_IN_CT, K_YEAR_KWH, K_WEATHER = "feed_in_ct", "year_kwh", "weather_provider"
# Where the load forecast comes from: the standard profile of EOS, or the measured history of the house.
K_LOAD_SOURCE, LOAD_PROFILE, LOAD_HISTORY = "load_source", "profile", "history"
LOAD_PROVIDERS = {LOAD_PROFILE: "LoadAkkudoktor", LOAD_HISTORY: "LoadImport"}
K_CAPACITY_KWH, K_MIN_SOC, K_MAX_SOC = "capacity_kwh", "min_soc", "max_soc"
# Efficiencies in percent. EOS takes them from the battery profile when they are not set.
K_CHARGE_EFF, K_DISCHARGE_EFF = "charge_efficiency_pct", "discharge_efficiency_pct"
EFFICIENCIES = ((K_CHARGE_EFF, "charge_efficiency", "effective_charging_efficiency"),
                (K_DISCHARGE_EFF, "discharge_efficiency", "effective_discharging_efficiency"))
K_RESOURCE, K_CHARGE_W, K_DISCHARGE_W = "resource_id", "max_charge_w", "max_discharge_w"
# Wear of the battery per kWh taken out of it; EOS only moves energy when the gain is higher.
K_WEAR_CT = "storage_cost_ct"
K_INVERTER_W, K_AC_CHARGE_W = "inverter_power_w", "ac_charge_power_w"
# Limits of the grid connection in W; 0 means no limit.
K_IMPORT_LIMIT_W, K_EXPORT_LIMIT_W = "import_limit_w", "export_limit_w"
K_HORIZON_H, K_PLAN_EVERY_MIN, K_TIMEZONE = "horizon_hours", "plan_every_min", "timezone"

PRICE_TIBBER, PRICE_FIXED = "tibber", "fixed"
PRICE_PROVIDERS = {PRICE_TIBBER: "ElecPriceTibber", PRICE_FIXED: "ElecPriceFixed"}
PV_SOLCAST = "PVForecastImport"  # the forecast is imported: this integration fetches it from Solcast
PV_PROVIDERS = ("PVForecastAkkudoktor", "PVForecastForecastSolar", PV_SOLCAST)
WEATHER_PROVIDERS = ("ClearOutside", "BrightSky", "OpenMeteo")
TOKEN_PATH = "elecprice/tibber/access_token"

PLANE_KEYS = ("name", "peakpower", "surface_tilt", "surface_azimuth", "inverter_paco")


def get(config, path: str):
    node = config
    for part in path.split("/"):
        if isinstance(node, list):
            node = node[int(part)] if part.isdigit() and int(part) < len(node) else None
        elif isinstance(node, dict):
            node = node.get(part)
        else:
            return None
    return node


def same(a, b) -> bool:
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= 1e-9 * max(1.0, abs(a), abs(b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return a == b


def window(value: float) -> dict:
    """One value for the whole day, in the time-window form EOS uses for prices."""
    return {"windows": [{"start_time": "00:00:00.000000", "duration": "1 day", "value": value}]}


def window_value(config, path: str):
    windows = get(config, path + "/windows")
    return windows[0].get("value") if isinstance(windows, list) and len(windows) == 1 else None


def plane_to_eos(plane: dict) -> dict:
    kwp = float(plane["kwp"])
    return {"name": plane.get("name") or "PV", "peakpower": kwp, "surface_tilt": float(plane["tilt"]),
            "surface_azimuth": float(plane["azimuth"]),
            "inverter_paco": int(plane.get("inverter_w") or round(kwp * 1000))}


def plan_writes(values: dict, config: dict) -> list[tuple[str, object]]:
    """The writes that bring EOS to the settings, in the order they must be sent."""
    out: list[tuple[str, object]] = []

    def put(path, value):
        if not same(get(config, path), value):
            out.append((path, value))

    def put_window(path, value):
        current = window_value(config, path)
        if current is None or not same(current, value):
            out.append((path, window(value)))

    for key in (K_LAT, K_LON):
        if values.get(key) is not None:
            put("general/" + key, float(values[key]))

    if values.get(K_PLANES):
        new = [plane_to_eos(plane) for plane in values[K_PLANES]]
        current = [{key: plane.get(key) for key in PLANE_KEYS} for plane in get(config, "pvforecast/planes") or []]
        limit = get(config, "pvforecast/max_planes") or 0
        if len(new) > limit:  # room first, then the planes
            out.append(("pvforecast/max_planes", len(new)))
        if not same(current, new):
            out.append(("pvforecast/planes", new))
        if len(new) < limit:
            out.append(("pvforecast/max_planes", len(new)))
    if values.get(K_PV_PROVIDER):
        put("pvforecast/provider", values[K_PV_PROVIDER])

    price = values.get(K_PRICE)
    if price == PRICE_TIBBER:
        if values.get(K_TOKEN):  # EOS never returns the token, so it cannot be compared
            out.append((TOKEN_PATH, values[K_TOKEN]))
        put("elecprice/provider", PRICE_PROVIDERS[PRICE_TIBBER])
    elif price == PRICE_FIXED and values.get(K_FIXED_CT) is not None:
        put_window("elecprice/elecpricefixed/elecprice_marketprice_amt_kwh", float(values[K_FIXED_CT]) / 100)
        put("elecprice/provider", PRICE_PROVIDERS[PRICE_FIXED])

    if values.get(K_FEED_IN_CT) is not None:
        put_window("feedintariff/feedintarifffixed/feed_in_tariff_amt_kwh", float(values[K_FEED_IN_CT]) / 100)
        put("feedintariff/provider", "FeedInTariffFixed")
    if values.get(K_YEAR_KWH) is not None:
        put("load/loadakkudoktor/loadakkudoktor_year_energy_kwh", float(values[K_YEAR_KWH]))
        put("load/provider", LOAD_PROVIDERS[values.get(K_LOAD_SOURCE) or LOAD_PROFILE])
    if values.get(K_WEATHER):
        put("weather/provider", values[K_WEATHER])

    out.extend(_battery_writes(values, config))

    inverter = _inverter(config, values.get(K_RESOURCE))
    if inverter:  # a new inverter is created together with the battery
        base = f"devices/inverters/{inverter}/profile_adjustment/"
        for key, target in ((K_INVERTER_W, "nominal_power_w"), (K_AC_CHARGE_W, "max_ac_charge_power_w")):
            if values.get(key):
                put(base + target, float(values[key]))
    for key, target in ((K_IMPORT_LIMIT_W, "import_limit_w"), (K_EXPORT_LIMIT_W, "export_limit_w")):
        if values.get(key) is not None:
            put("devices/grid_connection/" + target, float(values[key]) or None)
    if values.get(K_HORIZON_H):
        put("optimization/horizon_hours", int(values[K_HORIZON_H]))
    if values.get(K_PLAN_EVERY_MIN):
        put("ems/interval", float(values[K_PLAN_EVERY_MIN]) * 60)
        put("ems/mode", "OPTIMIZATION")  # without it EOS does not plan on its own
    if values.get(K_TIMEZONE):
        put("general/timezone_override", values[K_TIMEZONE])
    return out


def _inverter(config: dict, battery: str | None) -> str | None:
    """The inverter of the battery, else the first one."""
    inverters = get(config, "devices/inverters") or {}
    for name, inverter in inverters.items():
        if battery and inverter.get("battery_id") == battery:
            return name
    return next(iter(inverters), None)


def _battery_writes(values: dict, config: dict) -> list[tuple[str, object]]:
    device = values.get(K_RESOURCE)
    if not device or values.get(K_CAPACITY_KWH) is None:
        return []
    profile = {"nominal_capacity_wh": round(float(values[K_CAPACITY_KWH]) * 1000),
               "max_charge_power_w": float(values[K_CHARGE_W]),
               "max_discharge_power_w": float(values[K_DISCHARGE_W])}
    for key, target, _ in EFFICIENCIES:
        if values.get(key) is not None:
            profile[target] = round(float(values[key]) / 100, 4)
    limits = {"min_soc_percentage": int(values.get(K_MIN_SOC, 10)), "max_soc_percentage": int(values.get(K_MAX_SOC, 100))}
    if values.get(K_WEAR_CT) is not None:
        limits["levelized_cost_of_storage_amt_kwh"] = round(float(values[K_WEAR_CT]) / 100, 5)
    out: list[tuple[str, object]] = []
    batteries = get(config, "devices/batteries") or {}
    if device not in batteries:
        # A new EOS has no battery: create it, and an inverter when there is none.
        new = {"device_id": device, "battery_profile": "generic-lfp", "profile_adjustment": profile, **limits}
        out.append(("devices/batteries", {**batteries, device: new}))
        if not (get(config, "devices/inverters") or {}):
            power = float(values.get(K_INVERTER_W) or max(profile["max_charge_power_w"], profile["max_discharge_power_w"]))
            out.append(("devices/inverters", {"inverter1": {
                "device_id": "inverter1", "inverter_profile": "generic-hybrid", "battery_id": device,
                "profile_adjustment": {"nominal_power_w": power, "max_ac_charge_power_w": float(
                    values.get(K_AC_CHARGE_W) or profile["max_charge_power_w"])}}}))
        return out
    base = f"devices/batteries/{device}/"
    effective = {target: get(config, base + source) for _, target, source in EFFICIENCIES}
    for key, value in profile.items():
        current = get(config, base + "profile_adjustment/" + key)
        if current is None and key in effective:  # not set: EOS uses the value of the profile
            current = effective[key]
        if key in effective and current is not None and abs(float(current) - value) < 0.0006:
            continue  # the dialog shows one decimal of a percent
        if not same(current, value):
            out.append((base + "profile_adjustment/" + key, value))
    for key, value in limits.items():
        if not same(get(config, base + key), value):
            out.append((base + key, value))
    return out


def read_values(config: dict, device: str | None = None) -> dict:
    """The settings as EOS has them, to prefill the dialog. The token is never read."""
    values: dict = {}
    for key in (K_LAT, K_LON):
        if get(config, "general/" + key) is not None:
            values[key] = get(config, "general/" + key)
    planes = []
    for plane in get(config, "pvforecast/planes") or []:
        if plane.get("peakpower"):
            planes.append({"name": plane.get("name") or "PV", "kwp": plane["peakpower"],
                           "tilt": plane.get("surface_tilt") or 0, "azimuth": plane.get("surface_azimuth") or 180,
                           "inverter_w": plane.get("inverter_paco") or round(plane["peakpower"] * 1000)})
    if planes:
        values[K_PLANES] = planes
    if get(config, "pvforecast/provider") in PV_PROVIDERS:
        values[K_PV_PROVIDER] = get(config, "pvforecast/provider")
    for name, provider in PRICE_PROVIDERS.items():
        if get(config, "elecprice/provider") == provider:
            values[K_PRICE] = name
    fixed = window_value(config, "elecprice/elecpricefixed/elecprice_marketprice_amt_kwh")
    if fixed is not None:
        values[K_FIXED_CT] = round(fixed * 100, 3)
    feed_in = window_value(config, "feedintariff/feedintarifffixed/feed_in_tariff_amt_kwh")
    if feed_in is not None:
        values[K_FEED_IN_CT] = round(feed_in * 100, 3)
    year = get(config, "load/loadakkudoktor/loadakkudoktor_year_energy_kwh")
    if year:
        values[K_YEAR_KWH] = year
    for name, provider in LOAD_PROVIDERS.items():
        if get(config, "load/provider") == provider:
            values[K_LOAD_SOURCE] = name
    if get(config, "weather/provider") in WEATHER_PROVIDERS:
        values[K_WEATHER] = get(config, "weather/provider")
    batteries = get(config, "devices/batteries") or {}
    battery = batteries.get(device) if device else next(iter(batteries.values()), None)
    if battery:
        profile = battery.get("profile_adjustment") or {}
        values[K_RESOURCE] = battery.get("device_id") or device
        for key, source, scale in ((K_CAPACITY_KWH, "nominal_capacity_wh", 0.001), (K_CHARGE_W, "max_charge_power_w", 1),
                                   (K_DISCHARGE_W, "max_discharge_power_w", 1)):
            if profile.get(source):
                values[key] = round(profile[source] * scale, 3)
        for key, target, source in EFFICIENCIES:
            value = profile.get(target) or battery.get(source)
            if value:
                values[key] = round(value * 100, 1)
        for key, source in ((K_MIN_SOC, "min_soc_percentage"), (K_MAX_SOC, "max_soc_percentage")):
            if battery.get(source) is not None:
                values[key] = battery[source]
        if battery.get("levelized_cost_of_storage_amt_kwh") is not None:
            values[K_WEAR_CT] = round(battery["levelized_cost_of_storage_amt_kwh"] * 100, 3)
    inverter = (get(config, "devices/inverters") or {}).get(_inverter(config, values.get(K_RESOURCE)) or "") or {}
    for key, target in ((K_INVERTER_W, "nominal_power_w"), (K_AC_CHARGE_W, "max_ac_charge_power_w")):
        value = (inverter.get("profile_adjustment") or {}).get(target) or inverter.get("effective_" + target)
        if value:
            values[key] = value
    for key, target in ((K_IMPORT_LIMIT_W, "import_limit_w"), (K_EXPORT_LIMIT_W, "export_limit_w")):
        values[key] = get(config, "devices/grid_connection/" + target) or 0
    if get(config, "optimization/horizon_hours"):
        values[K_HORIZON_H] = get(config, "optimization/horizon_hours")
    if get(config, "ems/interval"):
        values[K_PLAN_EVERY_MIN] = round(get(config, "ems/interval") / 60, 1)
    if get(config, "general/timezone"):
        values[K_TIMEZONE] = get(config, "general/timezone")
    return values
