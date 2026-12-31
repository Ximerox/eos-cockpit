"""Constants of EOS Cockpit."""

DOMAIN = "eos_cockpit"

CONF_URL = "eos_url"
CONF_RESOURCE = "resource_id"
CONF_SOC = "soc_entity"
CONF_MAX_CHARGE_W = "max_charge_w"
CONF_MAX_DISCHARGE_W = "max_discharge_w"
CONF_DRIVER = "driver"
CONF_DRIVER_OPTIONS = "driver_options"
CONF_MAX_PLAN_AGE_MIN = "max_plan_age_min"
CONF_REASSERT_MIN = "reassert_min"
# Live power sensors for the panel; all optional.
CONF_PV_POWER = "pv_power_entity"
CONF_GRID_POWER = "grid_power_entity"
CONF_LOAD_POWER = "load_power_entity"
CONF_BATTERY_POWER = "battery_power_entity"
CONF_GRID_IMPORT_POSITIVE = "grid_positive_import"
CONF_BATTERY_CHARGE_POSITIVE = "battery_positive_charging"
# Solcast is fetched by this integration, so its key is kept here (EOS would ask too often for the free plan).
CONF_SOLCAST_KEY = "solcast_api_key"
CONF_SOLCAST_SITE = "solcast_site_id"
PANEL_URL = "eos-cockpit"
STATIC_URL = "/eos_cockpit_static"
FORECAST_KEYS = ("elecprice_marketprice_kwh", "pvforecast_ac_power", "loadforecast_power_w")

DEFAULT_URL = "http://homeassistant.local:8503"
DEFAULT_MAX_PLAN_AGE_MIN = 30
DEFAULT_REASSERT_MIN = 15
UPDATE_INTERVAL_S = 60

# Modes a driver has to understand. They are deliberately few, so every inverter fits.
MODE_NORMAL = "normal"  # self consumption, battery may charge and discharge
MODE_CHARGE = "charge"  # charge from the grid with power_w
MODE_HOLD = "hold"  # do not discharge; charging from PV stays possible
MODE_EXPORT = "export"  # discharge into the grid with power_w
MODES = (MODE_NORMAL, MODE_CHARGE, MODE_HOLD, MODE_EXPORT)
