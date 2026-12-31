"""Tests of the EOS configuration logic. Run: python tests/test_eos_config.py [EOS url]

With a url the test only reads from EOS.
"""

import importlib.util
import json
import pathlib
import sys
import urllib.request

path = pathlib.Path(__file__).parent.parent / "custom_components" / "eos_cockpit" / "eos_config.py"
spec = importlib.util.spec_from_file_location("eos_config", path)
ec = importlib.util.module_from_spec(spec)
sys.modules["eos_config"] = ec
spec.loader.exec_module(ec)

W = ec.window
CONFIG = {
    "general": {"latitude": 50.0, "longitude": 10.0},
    "pvforecast": {"provider": "PVForecastPVLib", "max_planes": 2, "planes": [
        {"name": "A", "peakpower": 5.0, "surface_tilt": 7.0, "surface_azimuth": 170.0, "inverter_paco": 5000, "loss": 14},
        {"name": "B", "peakpower": 4.8, "surface_tilt": 7.0, "surface_azimuth": 90.0, "inverter_paco": 4800, "loss": 14}]},
    "elecprice": {"provider": "ElecPriceFixed", "tibber": {"access_token": None},
                  "elecpricefixed": {"elecprice_marketprice_amt_kwh": W(0.32)}},
    "feedintariff": {"provider": "FeedInTariffFixed", "feedintarifffixed": {"feed_in_tariff_amt_kwh": W(0.073)}},
    "load": {"provider": "LoadAkkudoktor", "loadakkudoktor": {"loadakkudoktor_year_energy_kwh": 5400.0}},
    "weather": {"provider": "ClearOutside"},
    "devices": {"batteries": {"battery1": {"device_id": "battery1", "min_soc_percentage": 20, "max_soc_percentage": 100,
                                           "profile_adjustment": {"nominal_capacity_wh": 40000, "max_charge_power_w": 11000.0,
                                                                  "max_discharge_power_w": 20000.0}}},
                "inverters": {"inverter1": {"device_id": "inverter1"}}},
}


def test_roundtrip_writes_nothing():
    values = ec.read_values(CONFIG)
    assert values["planes"][1]["kwp"] == 4.8 and values["capacity_kwh"] == 40.0 and values["fixed_price_ct"] == 32.0
    assert values["price_provider"] == "fixed" and "pv_provider" not in values
    assert ec.plan_writes(values, CONFIG) == [], ec.plan_writes(values, CONFIG)


def test_changes():
    values = ec.read_values(CONFIG)
    values.update(planes=[{"name": "Dach", "kwp": 16.3, "tilt": 40, "azimuth": 171.6}], pv_provider="PVForecastAkkudoktor",
                  price_provider="tibber", tibber_token="x", capacity_kwh=40.4, max_discharge_w=11000, latitude=49.1)
    writes = ec.plan_writes(values, CONFIG)
    paths = [p for p, _ in writes]
    assert paths == ["general/latitude", "pvforecast/planes", "pvforecast/max_planes", "pvforecast/provider",
                     "elecprice/tibber/access_token", "elecprice/provider",
                     "devices/batteries/battery1/profile_adjustment/nominal_capacity_wh",
                     "devices/batteries/battery1/profile_adjustment/max_discharge_power_w"], paths
    d = dict(writes)
    assert d["pvforecast/planes"] == [{"name": "Dach", "peakpower": 16.3, "surface_tilt": 40.0,
                                       "surface_azimuth": 171.6, "inverter_paco": 16300}]
    assert d["pvforecast/max_planes"] == 1 and d["devices/batteries/battery1/profile_adjustment/nominal_capacity_wh"] == 40400


def test_more_planes_and_token():
    values = ec.read_values(CONFIG)
    values["planes"] = values["planes"] + [{"name": "C", "kwp": 1, "tilt": 60, "azimuth": 140, "inverter_w": 800}]
    values.update(price_provider="tibber", tibber_token=None)
    writes = ec.plan_writes(values, CONFIG)
    assert [p for p, _ in writes] == ["pvforecast/max_planes", "pvforecast/planes", "elecprice/provider"], writes
    assert writes[1][1][2]["inverter_paco"] == 800
    values.update(price_provider="fixed", fixed_price_ct=28.5, feed_in_ct=8)
    d = dict(ec.plan_writes(values, CONFIG))
    assert d["elecprice/elecpricefixed/elecprice_marketprice_amt_kwh"]["windows"][0]["value"] == 0.285
    assert abs(d["feedintariff/feedintarifffixed/feed_in_tariff_amt_kwh"]["windows"][0]["value"] - 0.08) < 1e-12
    assert "elecprice/provider" not in d


def test_inverter_grid_and_planning():
    config = json.loads(json.dumps(CONFIG))
    config["devices"]["inverters"]["inverter1"].update(battery_id="battery1", profile_adjustment={
        "nominal_power_w": 16000.0, "max_ac_charge_power_w": 12000.0})
    config["devices"]["grid_connection"] = {"import_limit_w": None, "export_limit_w": 9000.0}
    config.update(optimization={"horizon_hours": 26}, ems={"interval": 300.0, "mode": "OPTIMIZATION"},
                  general={**config["general"], "timezone": "Europe/Berlin", "timezone_override": "Europe/Berlin"})
    read = ec.read_values(config)
    assert read["inverter_power_w"] == 16000.0 and read["import_limit_w"] == 0 and read["export_limit_w"] == 9000.0, read
    assert read["horizon_hours"] == 26 and read["plan_every_min"] == 5.0 and read["timezone"] == "Europe/Berlin", read
    assert ec.plan_writes(read, config) == [], ec.plan_writes(read, config)
    d = dict(ec.plan_writes({**read, "inverter_power_w": 15000, "ac_charge_power_w": 11000, "import_limit_w": 14000,
                             "export_limit_w": 0, "horizon_hours": 24, "plan_every_min": 10, "storage_cost_ct": 2.5,
                             "timezone": "Europe/Vienna"}, config))
    assert d == {"devices/inverters/inverter1/profile_adjustment/nominal_power_w": 15000.0,
                 "devices/inverters/inverter1/profile_adjustment/max_ac_charge_power_w": 11000.0,
                 "devices/grid_connection/import_limit_w": 14000.0, "devices/grid_connection/export_limit_w": None,
                 "optimization/horizon_hours": 24, "ems/interval": 600.0, "general/timezone_override": "Europe/Vienna",
                 "devices/batteries/battery1/levelized_cost_of_storage_amt_kwh": 0.025}, d


def test_new_system():
    values = {"latitude": 1.0, "longitude": 2.0, "planes": [{"kwp": 5, "tilt": 30, "azimuth": 180}],
              "pv_provider": "PVForecastAkkudoktor", "price_provider": "fixed", "fixed_price_ct": 30, "feed_in_ct": 7,
              "year_kwh": 3500, "weather_provider": "BrightSky", "resource_id": "battery1", "capacity_kwh": 10,
              "max_charge_w": 5000, "max_discharge_w": 5000, "min_soc": 10, "max_soc": 100}
    d = dict(ec.plan_writes(values, {}))
    assert d["devices/batteries"]["battery1"]["profile_adjustment"]["nominal_capacity_wh"] == 10000
    assert d["devices/inverters"]["inverter1"]["battery_id"] == "battery1"
    assert d["pvforecast/max_planes"] == 1 and d["load/provider"] == "LoadAkkudoktor" and len(d) == 14, sorted(d)
    assert ec.plan_writes({}, {}) == []


def live(url):
    config = json.load(urllib.request.urlopen(url + "/v1/config", timeout=30))
    values = ec.read_values(config)
    shown = {k: v for k, v in values.items()}
    print("read from EOS:", json.dumps(shown))
    writes = ec.plan_writes(values, config)
    assert writes == [], writes
    print("roundtrip against live EOS writes nothing")


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print("ok", name)
    if len(sys.argv) > 1:
        live(sys.argv[1].rstrip("/"))
