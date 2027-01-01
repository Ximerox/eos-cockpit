/* EOS Cockpit panel. One file, no dependencies. Data: WebSocket command eos_cockpit/data,
   live values from hass.states, measured history from the recorder. */

const TEXT = {
  de: {
    title: "EOS Cockpit", now: "Jetzt", until: "bis", then: "danach", open_end: "bis zum Ende des Plans",
    target: "Soll-Leistung", last_action: "Letzte Aktion", plan_from: "Plan von", no_plan: "Kein Plan",
    control: "Steuerung", dry_run: "Trockenlauf", on: "an", off: "aus",
    status: { ok: "In Ordnung", eos_unreachable: "EOS nicht erreichbar", no_plan: "Kein Plan", plan_stale: "Plan veraltet",
      plan_expired: "Plan abgelaufen", no_instruction: "Kein Befehl für den Speicher", soc_missing: "Ladestand fehlt",
      soc_invalid: "Ladestand ungültig", load_history_missing: "Verbrauchsverlauf fehlt", solcast_setup: "Solcast-Zugang fehlt", solcast_limit: "Solcast: Tageslimit erreicht", solcast_failed: "Solcast nicht erreichbar" },
    mode: { normal: "Normalbetrieb", charge: "Netzladen", hold: "Entladen gesperrt", export: "Einspeisen aus Speicher" },
    soc: "Ladestand", price_now: "Strompreis jetzt", low: "Tief", high: "Hoch", at: "um",
    pv_today: "PV heute", measured: "gemessen", tomorrow: "morgen", forecast: "Prognose",
    cost: "Kosten laut Plan", import: "Netzbezug", export: "Einspeisung", autarky: "Autarkie laut Plan",
    of_load: "des Verbrauchs aus PV und Speicher", next: "Nächster Wechsel", none: "keiner",
    flow: "Energiefluss", pv: "PV", house: "Haus", battery: "Speicher", grid: "Netz",
    flow_hint: "Leistungssensoren unter Einstellungen > Geräte & Dienste > EOS Cockpit > Konfigurieren > Messwerte wählen.",
    chart_price: "Strompreis", chart_price_sub: "Bezugspreis in ct/kWh",
    chart_power: "Erzeugung und Verbrauch", chart_power_sub: "Leistung in kW",
    chart_soc: "Ladestand und Betriebsart", chart_soc_sub: "Ladestand in %, darunter die geplante Betriebsart",
    solid: "gemessen", dashed: "Prognose oder Plan", grid_plan: "Netzbezug laut Plan", minimum: "Minimum",
    schedule: "Fahrplan", table: "Werte als Tabelle", time: "Zeit", price: "Preis", load: "Verbrauch",
    mode_col: "Betriebsart", duration: "Dauer", loading: "Daten werden geladen …",
    s: {
      none: "– keine –", kept: "gespeichert – leer lassen zum Behalten", remove: "Entfernen", add_plane: "Weitere Fläche",
      save: "Speichern und an EOS übertragen", saving: "Wird übertragen …", discard: "Verwerfen", unsaved: "Ungespeicherte Änderungen",
      saved: "Gespeichert", saved_values: "Werte an EOS übertragen", saved_nothing: "Gespeichert. EOS hatte schon alle Werte.",
      error: "Fehler", missing: "Es fehlt", load_error: "Die Einstellungen konnten nicht geladen werden (nur für Administratoren)",
      eos_down: "EOS antwortet nicht, gezeigt werden die gespeicherten Werte", plane_incomplete: "Jede PV-Fläche braucht Leistung, Neigung und Ausrichtung.",
      control_desc: "Ob EOS Cockpit den Plan ausführt und ob dabei wirklich geschaltet wird.",
      script_note: "Jedes Skript erhält die Variablen mode, power_w (auch power), factor, eos_mode und minutes (auch dauer). Fehlt ein Skript für eine Betriebsart, läuft das Skript für Normalbetrieb.",
      ov_title: "Übersteuerung", ov_desc: "Eine Betriebsart für eine bestimmte Zeit erzwingen. Der Plan von EOS ruht so lange; danach gilt er wieder.",
      ov_active: "Übersteuert", ov_stop: "Beenden", ov_start: "Starten", ov_replace: "Ersetzen", ov_power: "Leistung", ov_duration: "Dauer",
      ov_dry: "Der Trockenlauf ist an: Es wird nur protokolliert, nichts geschaltet.", ov_live: "Die Anlage wird wirklich geschaltet, auch wenn die Steuerung aus ist.",
      ov_confirm: "Übersteuerung starten? Die Anlage wird wirklich geschaltet.",
      ov_modes: { normal: "Der Wechselrichter arbeitet selbstständig: Eigenverbrauch, Laden und Entladen nach Bedarf.", charge: "Der Speicher wird mit der angegebenen Leistung aus dem Netz geladen.",
        hold: "Der Speicher wird nicht entladen. Laden aus PV-Überschuss bleibt möglich.", export: "Der Speicher speist mit der angegebenen Leistung ins Netz ein. Braucht ein Steuermodul, das das kann." },
      pv_providers: { PVForecastAkkudoktor: "Akkudoktor (ohne Zugang)", PVForecastForecastSolar: "Forecast.Solar (ohne Zugang)", PVForecastImport: "Solcast (eigener Zugang)" },
      price_providers: { tibber: "Tibber (dynamisch)", fixed: "Fester Preis" },
      load_sources: { profile: "Standardprofil nach Jahresverbrauch", history: "Aus dem gemessenen Verbrauch" },
      sec: {
        conn: ["EOS-Server", "Die Adresse, unter der Home Assistant den EOS-Server erreicht."],
        location: ["Standort", "Für Wetter, Sonnenstand und PV-Prognose. Vorbelegt aus EOS oder Home Assistant."],
        pv: ["PV-Anlage", "Jede Dachfläche mit eigener Ausrichtung ist eine Fläche. Die Angaben braucht die PV-Prognose von Akkudoktor und Forecast.Solar; Solcast rechnet mit der Anlage aus deinem Solcast-Konto."],
        price: ["Strompreis", "Woher die Bezugspreise kommen und was die Einspeisung bringt. Aus dem Unterschied entscheidet EOS, wann sich Laden und Entladen lohnt."],
        load: ["Verbrauch und Wetter", "Wie der Hausverbrauch vorhergesagt wird und woher das Wetter kommt."],
        battery: ["Speicher", "Größe, Leistung und Grenzen des Speichers. EOS plant nur innerhalb dieser Grenzen."],
        inverter: ["Wechselrichter und Netzanschluss", "Was der Wechselrichter leisten kann und was der Netzanschluss hergibt. Grenzen von 0 bedeuten: keine Grenze."],
        planning: ["Planung", "Wie weit und wie oft EOS plant, und wie lange EOS Cockpit einem Plan vertraut."],
        meas: ["Messwerte", "Leistungssensoren für Energiefluss und Diagramme. Der Hausverbrauch dient auch der Lastprognose aus dem Verlauf. Alle Felder sind freiwillig."],
        driver: ["Steuermodul", "Wie EOS Cockpit den Plan an deine Anlage weitergibt."],
      },
      f: {
        eos_url: ["Adresse", "Zum Beispiel http://homeassistant.local:8503"],
        latitude: ["Breitengrad", ""], longitude: ["Längengrad", ""], timezone: ["Zeitzone", "Zum Beispiel Europe/Berlin."],
        plane_name: ["Name", ""], plane_kwp: ["Leistung", ""], plane_tilt: ["Neigung", "0° = flach, 90° = senkrecht"],
        plane_azimuth: ["Ausrichtung", "90° = Ost, 180° = Süd, 270° = West"], plane_inverter_w: ["Wechselrichter", "Leer = wie Modulleistung"],
        pv_provider: ["Prognose-Anbieter", "Akkudoktor und Forecast.Solar rechnen aus Standort und Flächen. Solcast braucht ein eigenes Konto."],
        solcast_api_key: ["Solcast API-Schlüssel", "Aus toolkit.solcast.com.au. Wird in Home Assistant gespeichert."],
        solcast_site_id: ["Solcast Anlagen-ID", "Die Resource ID deiner Anlage. Abruf alle 3 Stunden (8 am Tag, frei sind 10)."],
        price_provider: ["Quelle", ""], tibber_token: ["Tibber Zugangs-Token", "Aus developer.tibber.com. Geht nur an EOS und wird hier nicht gespeichert."],
        fixed_price_ct: ["Arbeitspreis brutto", "Mit einem festen Preis hat EOS kaum etwas zu optimieren."],
        feed_in_ct: ["Einspeisevergütung", "Was du je eingespeister kWh bekommst."],
        load_source: ["Lastprognose", "Aus dem gemessenen Verbrauch: Stundenmittel der letzten vier Wochen, zur Hälfte vom gleichen Wochentag. Braucht den Sensor „Hausverbrauch“."],
        year_kwh: ["Jahresverbrauch", "Für das Standardprofil."], weather_provider: ["Wetterdienst", "Alle drei brauchen keinen Zugang."],
        resource_id: ["Speicher in EOS", "Der Name, unter dem EOS den Speicher führt."],
        soc_entity: ["Ladestand-Sensor", "In Prozent. Wird jede Minute an EOS gemeldet; ohne ihn plant EOS mit leerem Speicher."],
        capacity_kwh: ["Nutzbare Kapazität", ""], max_charge_w: ["Maximale Ladeleistung", ""], max_discharge_w: ["Maximale Entladeleistung", ""],
        charge_efficiency_pct: ["Wirkungsgrad Laden", "Anteil der Energie, der im Speicher ankommt."], discharge_efficiency_pct: ["Wirkungsgrad Entladen", "Anteil der Energie, der wieder herauskommt."],
        min_soc: ["Minimaler Ladestand", "Darunter entlädt EOS nicht."], max_soc: ["Maximaler Ladestand", "Darüber lädt EOS nicht."],
        storage_cost_ct: ["Verschleißkosten", "Kosten je kWh, die durch den Speicher geht. EOS verschiebt Energie nur, wenn der Gewinn höher ist. 0 = Verschleiß zählt nicht."],
        inverter_power_w: ["Nennleistung Wechselrichter", "Was der Wechselrichter höchstens abgeben kann."],
        ac_charge_power_w: ["Maximale Ladeleistung aus dem Netz", "Wie schnell der Speicher aus dem Netz geladen werden kann."],
        import_limit_w: ["Bezugsgrenze", "Höchster Netzbezug, zum Beispiel wegen der Hausanschluss-Sicherung. 0 = keine."],
        export_limit_w: ["Einspeisegrenze", "Höchste Einspeisung, zum Beispiel bei einer Begrenzung durch den Netzbetreiber. 0 = keine."],
        horizon_hours: ["Planungshorizont", "Wie viele Stunden EOS vorausplant. Üblich sind 24 bis 48."],
        plan_every_min: ["Neu planen alle", "EOS rechnet in diesem Abstand von selbst neu."],
        max_plan_age_min: ["Plan gilt höchstens", "Ist der Plan älter, etwa weil EOS ausgefallen ist, geht die Anlage in den Normalbetrieb."],
        reassert_min: ["Befehl wiederholen nach", "Der aktuelle Befehl wird in diesem Abstand erneut gesendet, falls ihn etwas überschrieben hat."],
        pv_power_entity: ["PV-Leistung", ""], load_power_entity: ["Hausverbrauch", ""], grid_power_entity: ["Netzleistung", ""], battery_power_entity: ["Speicherleistung", ""],
        grid_positive_import: ["Netz: positiv bedeutet Bezug", "Ausschalten, wenn dein Sensor Einspeisung positiv zählt."],
        battery_positive_charging: ["Speicher: positiv bedeutet Laden", "Ausschalten, wenn dein Sensor Entladen positiv zählt."],
        driver: ["Modul", "„Eigene Skripte“ passt zu jedem Wechselrichter. „Keines“ zeigt nur an."],
      },
    },
    tabs: { overview: "Übersicht", forecast: "Prognose", log: "Log", settings: "Einstellungen" },
    log: {
      title: "Log", desc: "Was an EOS ging, was von EOS kam, was geschaltet wurde und was schiefging. Wiederholungen sind zusammengefasst. Das Log beginnt mit jedem Neustart von Home Assistant neu.",
      all: "Alle", kinds: { out: "An EOS", in: "Empfangen", switch: "Schalten", error: "Fehler" }, refresh: "Aktualisieren", empty: "Noch keine Einträge.",
      times: "mal seit", details: "Details", steady: "keine Wechsel",
      soc: (d) => `Ladestand ${d.percent} % gemeldet`,
      load_import: (d) => `Lastprognose übergeben: ${d.values} Stunden, heute ${String(d.kwh_today).replace(".", ",")} kWh`,
      pv_import: (d) => `PV-Prognose (Solcast) übergeben: ${d.values} Werte`,
      config: (d) => `Konfiguration geschrieben: ${d.writes.length} ${d.writes.length === 1 ? "Wert" : "Werte"}`,
      plan: "Neuer Plan", solcast: "Solcast abgerufen", costs: "Kosten",
      dry_run: "Trockenlauf, nicht geschaltet", applied: "Geschaltet", override_on: "Übersteuerung gestartet", override_off: "Übersteuerung beendet",
      eos_error: "EOS-Fehler", solcast_error: "Solcast-Fehler", switch_error: "Schalten fehlgeschlagen",
      reasons: { plan: "laut Plan", override: "Übersteuerung", released: "Rückgabe an den Wechselrichter" },
    },
    timeline: "Was passiert wann?", timeline_price: "Strompreis: blass = günstig", timeline_dear: "kräftig = teuer", row_price: "Netzstrompreis", row_battery: "Speicher",
    control_title: "Steuerung", control_desc: "Aus: EOS Cockpit zeigt den Plan nur an. An: der Plan wird ausgeführt.",
    dry_desc: "An: Es wird nur protokolliert, was geschaltet würde. Aus: Die Anlage wird wirklich geschaltet.",
    effect_now: "Wirkung jetzt", sources: "Datenquellen", src_pv: "PV-Prognose", src_load: "Lastprognose", src_eos: "EOS-Server", src_battery: "Speicher", src_driver: "Steuermodul",
    load_history: "aus gemessenem Verbrauch", load_profile: "Standardprofil nach Jahresverbrauch", hours_history: "Stunden Verlauf", today: "heute", fetched: "abgerufen",
    open_config: "Einstellungen ändern", config_hint: "Standort, PV, Strompreis, Verbrauch, Speicher, Messwerte und Steuerung stellst du im Dialog der Integration ein.",
    drivers: { none: "keines (nur Anzeige)", script: "Eigene Skripte", victron_gx: "Victron GX" },
    avg_price: "Ø Preis", later: "danach bis", losses: "Verluste", bands: "Farbige Bänder: geplante Betriebsart",
    confirm_live: "Trockenlauf ausschalten? Solange die Steuerung an ist, schaltet EOS Cockpit dann wirklich deine Anlage.",
    confirm_control: "Steuerung einschalten? Ohne Trockenlauf schaltet EOS Cockpit dann wirklich deine Anlage.",
    live: "schaltet die Anlage", simulated: "protokolliert nur", idle: "nur Anzeige", hours: "h", minutes: "min",
  },
  en: {
    title: "EOS Cockpit", now: "Now", until: "until", then: "then", open_end: "until the end of the plan",
    target: "Target power", last_action: "Last action", plan_from: "Plan from", no_plan: "No plan",
    control: "Control", dry_run: "Dry run", on: "on", off: "off",
    status: { ok: "OK", eos_unreachable: "EOS unreachable", no_plan: "No plan", plan_stale: "Plan stale",
      plan_expired: "Plan expired", no_instruction: "No instruction for the battery", soc_missing: "State of charge missing",
      soc_invalid: "State of charge invalid", load_history_missing: "Consumption history missing", solcast_setup: "Solcast account missing", solcast_limit: "Solcast: daily limit reached", solcast_failed: "Solcast unreachable" },
    mode: { normal: "Normal operation", charge: "Grid charge", hold: "Discharge blocked", export: "Export from battery" },
    soc: "State of charge", price_now: "Price now", low: "Low", high: "High", at: "at",
    pv_today: "PV today", measured: "measured", tomorrow: "tomorrow", forecast: "Forecast",
    cost: "Cost by plan", import: "Grid import", export: "Feed-in", autarky: "Self-sufficiency by plan",
    of_load: "of the consumption from PV and battery", next: "Next change", none: "none",
    flow: "Energy flow", pv: "PV", house: "House", battery: "Battery", grid: "Grid",
    flow_hint: "Pick power sensors under Settings > Devices & services > EOS Cockpit > Configure > Measurements.",
    chart_price: "Electricity price", chart_price_sub: "Import price in ct/kWh",
    chart_power: "Generation and consumption", chart_power_sub: "Power in kW",
    chart_soc: "State of charge and mode", chart_soc_sub: "State of charge in %, the planned mode below",
    solid: "measured", dashed: "forecast or plan", grid_plan: "Grid import by plan", minimum: "Minimum",
    schedule: "Schedule", table: "Values as a table", time: "Time", price: "Price", load: "Consumption",
    mode_col: "Mode", duration: "Duration", loading: "Loading data …",
    s: {
      none: "– none –", kept: "stored – leave empty to keep", remove: "Remove", add_plane: "Another plane",
      save: "Save and send to EOS", saving: "Sending …", discard: "Discard", unsaved: "Unsaved changes",
      saved: "Saved", saved_values: "values sent to EOS", saved_nothing: "Saved. EOS already had all values.",
      error: "Error", missing: "Missing", load_error: "The settings could not be loaded (administrators only)",
      eos_down: "EOS does not answer, the stored values are shown", plane_incomplete: "Every PV plane needs power, tilt and azimuth.",
      control_desc: "Whether EOS Cockpit carries out the plan and whether it really switches.",
      script_note: "Every script gets the variables mode, power_w (also power), factor, eos_mode and minutes (also dauer). Without a script for a mode, the script for normal operation runs.",
      ov_title: "Override", ov_desc: "Force a mode for a set time. The plan of EOS rests meanwhile and applies again afterwards.",
      ov_active: "Overridden", ov_stop: "End", ov_start: "Start", ov_replace: "Replace", ov_power: "Power", ov_duration: "Duration",
      ov_dry: "The dry run is on: it is only logged, nothing is switched.", ov_live: "The system is really switched, even when control is off.",
      ov_confirm: "Start the override? The system is really switched.",
      ov_modes: { normal: "The inverter works on its own: self consumption, charging and discharging as needed.", charge: "The battery is charged from the grid with the given power.",
        hold: "The battery is not discharged. Charging from PV surplus stays possible.", export: "The battery feeds the grid with the given power. Needs a control module that can do it." },
      pv_providers: { PVForecastAkkudoktor: "Akkudoktor (no account)", PVForecastForecastSolar: "Forecast.Solar (no account)", PVForecastImport: "Solcast (own account)" },
      price_providers: { tibber: "Tibber (dynamic)", fixed: "Fixed price" },
      load_sources: { profile: "Standard profile by yearly consumption", history: "From measured consumption" },
      sec: {
        conn: ["EOS server", "The address at which Home Assistant reaches the EOS server."],
        location: ["Location", "For weather, sun position and PV forecast. Prefilled from EOS or Home Assistant."],
        pv: ["PV system", "Every roof side with its own orientation is a plane. Akkudoktor and Forecast.Solar need these values; Solcast uses the site of your Solcast account."],
        price: ["Electricity price", "Where import prices come from and what feed-in pays. From the difference EOS decides when charging and discharging pay off."],
        load: ["Consumption and weather", "How the consumption of the house is forecast and where the weather comes from."],
        battery: ["Battery", "Size, power and limits of the battery. EOS plans only within these limits."],
        inverter: ["Inverter and grid connection", "What the inverter can deliver and what the grid connection allows. A limit of 0 means no limit."],
        planning: ["Planning", "How far and how often EOS plans, and how long EOS Cockpit trusts a plan."],
        meas: ["Measurements", "Power sensors for the energy flow and the charts. House consumption also feeds the load forecast from history. All fields are optional."],
        driver: ["Control module", "How EOS Cockpit hands the plan to your system."],
      },
      f: {
        eos_url: ["Address", "For example http://homeassistant.local:8503"],
        latitude: ["Latitude", ""], longitude: ["Longitude", ""], timezone: ["Time zone", "For example Europe/Berlin."],
        plane_name: ["Name", ""], plane_kwp: ["Power", ""], plane_tilt: ["Tilt", "0° = flat, 90° = vertical"],
        plane_azimuth: ["Azimuth", "90° = east, 180° = south, 270° = west"], plane_inverter_w: ["Inverter", "Empty = as module power"],
        pv_provider: ["Forecast provider", "Akkudoktor and Forecast.Solar calculate from location and planes. Solcast needs an own account."],
        solcast_api_key: ["Solcast API key", "From toolkit.solcast.com.au. Stored in Home Assistant."],
        solcast_site_id: ["Solcast site id", "The resource id of your site. Fetched every 3 hours (8 a day, 10 are free)."],
        price_provider: ["Source", ""], tibber_token: ["Tibber access token", "From developer.tibber.com. Goes to EOS only and is not stored here."],
        fixed_price_ct: ["Energy price gross", "With a fixed price EOS has little to optimise."],
        feed_in_ct: ["Feed-in tariff", "What you get per kWh fed in."],
        load_source: ["Load forecast", "From measured consumption: hourly mean of the last four weeks, half of it from the same weekday. Needs the sensor “House consumption”."],
        year_kwh: ["Yearly consumption", "For the standard profile."], weather_provider: ["Weather service", "None of the three needs an account."],
        resource_id: ["Battery in EOS", "The name under which EOS knows the battery."],
        soc_entity: ["State of charge sensor", "In percent. Sent to EOS every minute; without it EOS plans with an empty battery."],
        capacity_kwh: ["Usable capacity", ""], max_charge_w: ["Maximum charge power", ""], max_discharge_w: ["Maximum discharge power", ""],
        charge_efficiency_pct: ["Charge efficiency", "Share of the energy that arrives in the battery."], discharge_efficiency_pct: ["Discharge efficiency", "Share of the energy that comes out again."],
        min_soc: ["Minimum state of charge", "EOS does not discharge below it."], max_soc: ["Maximum state of charge", "EOS does not charge above it."],
        storage_cost_ct: ["Wear cost", "Cost per kWh that passes through the battery. EOS moves energy only when the gain is higher. 0 = wear does not count."],
        inverter_power_w: ["Inverter rated power", "The most the inverter can deliver."],
        ac_charge_power_w: ["Maximum charge power from the grid", "How fast the battery can be charged from the grid."],
        import_limit_w: ["Import limit", "Highest grid import, for example because of the main fuse. 0 = none."],
        export_limit_w: ["Export limit", "Highest feed-in, for example when the grid operator limits it. 0 = none."],
        horizon_hours: ["Planning horizon", "How many hours EOS plans ahead. 24 to 48 is usual."],
        plan_every_min: ["Plan again every", "EOS recalculates on its own at this interval."],
        max_plan_age_min: ["Plan is valid for at most", "When the plan is older, for example because EOS is down, the system goes to normal operation."],
        reassert_min: ["Repeat the command after", "The current command is sent again at this interval, in case something overwrote it."],
        pv_power_entity: ["PV power", ""], load_power_entity: ["House consumption", ""], grid_power_entity: ["Grid power", ""], battery_power_entity: ["Battery power", ""],
        grid_positive_import: ["Grid: positive means import", "Turn off when your sensor counts feed-in as positive."],
        battery_positive_charging: ["Battery: positive means charging", "Turn off when your sensor counts discharging as positive."],
        driver: ["Module", "“Own scripts” fits every inverter. “None” only displays."],
      },
    },
    tabs: { overview: "Overview", forecast: "Forecast", log: "Log", settings: "Settings" },
    log: {
      title: "Log", desc: "What went to EOS, what came from EOS, what was switched and what failed. Repeats are folded. The log starts anew with every restart of Home Assistant.",
      all: "All", kinds: { out: "To EOS", in: "Received", switch: "Switching", error: "Errors" }, refresh: "Refresh", empty: "No entries yet.",
      times: "times since", details: "Details", steady: "no changes",
      soc: (d) => `State of charge ${d.percent} % reported`,
      load_import: (d) => `Load forecast handed over: ${d.values} hours, today ${d.kwh_today} kWh`,
      pv_import: (d) => `PV forecast (Solcast) handed over: ${d.values} values`,
      config: (d) => `Configuration written: ${d.writes.length} ${d.writes.length === 1 ? "value" : "values"}`,
      plan: "New plan", solcast: "Solcast fetched", costs: "costs",
      dry_run: "Dry run, not switched", applied: "Switched", override_on: "Override started", override_off: "Override ended",
      eos_error: "EOS error", solcast_error: "Solcast error", switch_error: "Switching failed",
      reasons: { plan: "by plan", override: "override", released: "handed back to the inverter" },
    },
    timeline: "What happens when?", timeline_price: "Price: pale = cheap", timeline_dear: "strong = expensive", row_price: "Grid price", row_battery: "Battery",
    control_title: "Control", control_desc: "Off: EOS Cockpit only shows the plan. On: the plan is carried out.",
    dry_desc: "On: only logs what would be switched. Off: the system is really switched.",
    effect_now: "Effect now", sources: "Data sources", src_pv: "PV forecast", src_load: "Load forecast", src_eos: "EOS server", src_battery: "Battery", src_driver: "Control module",
    load_history: "from measured consumption", load_profile: "standard profile by yearly consumption", hours_history: "hours of history", today: "today", fetched: "fetched",
    open_config: "Change settings", config_hint: "Location, PV, price, consumption, battery, measurements and control are set in the dialog of the integration.",
    drivers: { none: "none (display only)", script: "Own scripts", victron_gx: "Victron GX" },
    avg_price: "Avg. price", later: "then up to", losses: "Losses", bands: "Coloured bands: planned mode",
    confirm_live: "Turn off the dry run? While control is on, EOS Cockpit then really switches your system.",
    confirm_control: "Turn on control? Without the dry run, EOS Cockpit then really switches your system.",
    live: "switches the system", simulated: "only logs", idle: "display only", hours: "h", minutes: "min",
  },
};

const HOUR = 3600e3;
const esc = (value) => String(value).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const MODES = ["normal", "charge", "hold", "export"];
const EOS_MODES = { SELF_CONSUMPTION: "normal", PEAK_SHAVING: "normal", FORCED_CHARGE: "charge", GRID_SUPPORT_IMPORT: "charge", NON_EXPORT: "hold", IDLE: "hold", GRID_SUPPORT_EXPORT: "export" };

const STYLE = `
:host { display:block; min-height:100vh; background:var(--primary-background-color); color:var(--primary-text-color);
  font-family:system-ui,-apple-system,"Segoe UI",sans-serif; -webkit-font-smoothing:antialiased;
  --ink:var(--primary-text-color); --ink2:var(--secondary-text-color); --card:var(--card-background-color,#fff);
  --line:var(--divider-color,#e7e7e7);
  --pv:#f2a600; --load:#257de0; --grid:#f47230; --bat:#00b894; --price:#6a4ce2;
  --m-normal:#c2c2c2; --m-charge:#257de0; --m-hold:#f47230; --m-export:#ee7fac;
  --good:#0aac23; --warn:#fbb315; --crit:#dc3c3d; }
:host([dark]) { --pv:#d28e05; --load:#338ced; --grid:#e76624; --bat:#00a888; --price:#9887ef;
  --m-normal:#474747; --m-charge:#338ced; --m-hold:#e76624; --m-export:#e24d8b; }
* { box-sizing:border-box; }
.wrap { max-width:1500px; margin:0 auto; padding:16px 20px 48px; }
header { display:flex; align-items:center; gap:12px; flex-wrap:wrap; margin-bottom:16px; }
h1 { font-size:22px; font-weight:600; margin:0 auto 0 0; letter-spacing:-.01em; }
.pill { display:inline-flex; align-items:center; gap:8px; height:32px; padding:0 12px; border-radius:16px;
  background:var(--card); border:1px solid var(--line); font-size:13px; color:var(--ink); white-space:nowrap; }
button.pill { cursor:pointer; font:inherit; font-size:13px; }
button.pill:hover { border-color:var(--ink2); }
.dot { width:8px; height:8px; border-radius:50%; background:var(--ink2); flex:none; }
.dot.good { background:var(--good); } .dot.warn { background:var(--warn); } .dot.crit { background:var(--crit); }
.muted { color:var(--ink2); }
.card { background:var(--card); border:1px solid var(--line); border-radius:14px; padding:18px 20px; min-width:0; }
nav { display:flex; gap:4px; margin:-4px 0 16px; border-bottom:1px solid var(--line); overflow-x:auto; }
nav button { font:inherit; font-size:14px; font-weight:500; color:var(--ink2); background:none; border:0; border-bottom:2px solid transparent;
  padding:10px 14px; margin-bottom:-1px; cursor:pointer; white-space:nowrap; }
nav button:hover { color:var(--ink); }
nav button[aria-selected="true"] { color:var(--ink); border-bottom-color:var(--primary-color,#257de0); }
.stack { display:grid; gap:16px; }
.timeline text { fill:var(--ink2); font-size:11.5px; font-variant-numeric:tabular-nums; }
.timeline text.row { fill:var(--ink); font-size:12.5px; font-weight:500; } .timeline text.seg { fill:var(--ink); font-size:12px; font-weight:600; }
.timeline text.day { fill:var(--ink); font-weight:600; }
.timeline svg { display:block; width:100%; overflow:visible; }
.ramp { width:44px; height:10px; border-radius:3px; background:linear-gradient(90deg,color-mix(in srgb,var(--price) 15%,transparent),var(--price)); display:inline-block; }
.rows { display:grid; gap:0; } .rowline { display:flex; gap:16px; align-items:center; justify-content:space-between; padding:14px 0; border-bottom:1px solid var(--line); }
.rowline:last-child { border-bottom:0; } .rowline b { font-weight:600; font-size:14px; } .rowline p { margin:2px 0 0; font-size:12.5px; color:var(--ink2); max-width:60ch; }
.rowline .val { font-size:13.5px; text-align:right; } .rowline .val small { display:block; color:var(--ink2); font-size:12px; }
button.sw { flex:none; width:46px; height:26px; border-radius:13px; border:1px solid var(--line); background:var(--line); position:relative; cursor:pointer; padding:0; }
button.sw::after { content:""; position:absolute; top:2px; left:2px; width:20px; height:20px; border-radius:50%; background:var(--card); box-shadow:0 1px 3px rgba(0,0,0,.3); transition:left .15s; }
button.sw[aria-pressed="true"] { background:var(--primary-color,#257de0); border-color:var(--primary-color,#257de0); } button.sw[aria-pressed="true"]::after { left:22px; }
button.cta { flex:none; white-space:nowrap; font:inherit; font-size:14px; font-weight:500; height:36px; padding:0 16px; border-radius:18px; border:0; cursor:pointer;
  background:var(--primary-color,#257de0); color:var(--text-primary-color,#fff); }
.two { display:grid; grid-template-columns:repeat(auto-fit,minmax(340px,1fr)); gap:16px; align-items:start; }
.grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(230px,1fr)); gap:16px 20px; margin-top:12px; align-items:start; }
section.card .desc, .two .card .desc { font-size:13px; max-width:80ch; line-height:1.4; }
.fld { display:grid; gap:6px; font-size:13px; align-content:start; } .fld .lab { font-weight:600; color:var(--ink); }
.fld small { color:var(--ink2); font-size:12px; line-height:1.35; } .wide { grid-column:1/-1; }
.fld input, .fld select { font:inherit; font-size:14px; color:var(--ink); background:var(--primary-background-color); border:1px solid var(--line);
  border-radius:8px; height:38px; padding:0 10px; width:100%; box-sizing:border-box; }
.fld input:focus-visible, .fld select:focus-visible, button:focus-visible { outline:2px solid var(--primary-color,#257de0); outline-offset:1px; }
.fld input[type=number] { -moz-appearance:textfield; appearance:textfield; } .fld input::-webkit-inner-spin-button { -webkit-appearance:none; }
.inp { position:relative; display:block; } .inp em { position:absolute; right:10px; top:50%; transform:translateY(-50%); color:var(--ink2); font-style:normal; font-size:12.5px; pointer-events:none; }
.inp input { padding-right:58px; }
.fld.inline { grid-template-columns:1fr auto; align-items:center; column-gap:12px; } .fld.inline small { grid-column:1/-1; }
.plane { grid-column:1/-1; display:grid; grid-template-columns:repeat(auto-fill,minmax(150px,1fr)); gap:12px 16px; padding:14px; border:1px solid var(--line); border-radius:12px; align-items:start; }
.plane button { align-self:end; margin-bottom:1px; }
button.ghost { font:inherit; font-size:13.5px; font-weight:500; height:36px; padding:0 14px; border-radius:18px; border:1px solid var(--line); background:none; color:var(--ink); cursor:pointer; white-space:nowrap; }
button.ghost:hover { border-color:var(--ink2); } button[disabled] { opacity:.5; cursor:default; }
button.ghost.wide { justify-self:start; }
.note { font-size:12.5px; color:var(--ink2); margin:10px 0 0; line-height:1.4; max-width:80ch; } .note.crit { color:var(--crit); }
.savebar { position:sticky; bottom:12px; display:flex; gap:12px; align-items:center; justify-content:flex-end; flex-wrap:wrap; padding:12px 16px;
  background:var(--card); border:1px solid var(--line); border-radius:14px; box-shadow:0 6px 24px rgba(0,0,0,.25); z-index:2; }
.seg { display:flex; flex-wrap:wrap; gap:6px; margin-top:4px; }
.seg button { font:inherit; font-size:13.5px; height:34px; padding:0 12px; border-radius:17px; border:1px solid var(--line); background:none; color:var(--ink); cursor:pointer; display:inline-flex; align-items:center; }
.seg button[aria-pressed="true"] { border-color:var(--primary-color,#257de0); box-shadow:inset 0 0 0 1px var(--primary-color,#257de0); font-weight:600; }
.ovform .rowline { border-bottom:0; padding-bottom:0; }
.chips { display:flex; gap:6px; flex-wrap:wrap; align-items:center; }
.logrow { display:grid; grid-template-columns:132px 120px minmax(0,1fr); gap:12px; padding:10px 0; border-bottom:1px solid var(--line); font-size:13.5px; align-items:start; }
.logrow:last-child { border-bottom:0; } .logrow time { color:var(--ink2); font-variant-numeric:tabular-nums; }
.logrow .kind { display:inline-flex; align-items:center; gap:7px; font-weight:600; font-size:12.5px; }
.logrow .kind svg { width:14px; height:14px; flex:none; } .logrow .rep { color:var(--ink2); font-size:12px; margin-left:8px; white-space:nowrap; }
.logrow details { margin-top:4px; } .logrow summary { cursor:pointer; color:var(--ink2); font-size:12px; }
.logrow pre { margin:6px 0 0; padding:10px; background:var(--primary-background-color); border:1px solid var(--line); border-radius:8px; font-size:12px; overflow:auto; max-height:260px; white-space:pre-wrap; word-break:break-word; color:var(--ink); }
.k-out { color:var(--load); } .k-in { color:var(--bat); } .k-switch { color:var(--warn); } .k-error { color:var(--crit); } .logrow .kind span { color:var(--ink); }
@media (max-width:700px) { .logrow { grid-template-columns:1fr; gap:2px; } }
.top { display:grid; grid-template-columns:minmax(0,1.6fr) minmax(300px,1fr); gap:16px; }
.left { display:grid; gap:16px; align-content:start; min-width:0; }
.hero .label, .tile .label, .card h2 { font-size:13px; font-weight:500; color:var(--ink2); margin:0; }
.hero .value { font-size:48px; line-height:1.1; font-weight:600; letter-spacing:-.02em; margin:6px 0 8px; }
.hero .sub { font-size:15px; } .hero .sub + .sub { margin-top:4px; color:var(--ink2); font-size:13px; }
.swatch { display:inline-block; width:10px; height:10px; border-radius:3px; margin-right:8px; vertical-align:baseline; }
.tiles { display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:16px; }
.tile .value { font-size:28px; font-weight:600; letter-spacing:-.01em; margin:6px 0 4px; }
.tile .value small { font-size:15px; font-weight:500; color:var(--ink2); margin-left:4px; }
.tile .sub { font-size:12.5px; color:var(--ink2); line-height:1.45; }
.meter { height:6px; border-radius:3px; background:color-mix(in srgb,var(--bat) 22%,transparent); margin-top:10px; overflow:hidden; }
.meter i { display:block; height:100%; border-radius:3px; background:var(--bat); }
.flow { display:flex; flex-direction:column; } #flow { flex:1; display:flex; flex-direction:column; justify-content:center; }
.flow svg { display:block; width:100%; height:auto; max-height:460px; }
.flow .hint { font-size:12.5px; color:var(--ink2); margin-top:8px; }
.flow text { fill:var(--ink); font-size:13px; } .flow text.k { fill:var(--ink2); font-size:12px; }
.flow text.v { font-weight:600; font-size:15px; }
.flow .wire { stroke:var(--line); stroke-width:2; fill:none; }
.flow .run { stroke-width:2.5; fill:none; stroke-linecap:round; stroke-dasharray:2 10; animation:run 1.1s linear infinite; }
.flow .run.rev { animation-direction:reverse; }
@keyframes run { to { stroke-dashoffset:-24; } }
@media (prefers-reduced-motion:reduce) { .flow .run { animation:none; stroke-dasharray:none; } }
.charts { display:grid; gap:16px; }
.card h2 { font-size:16px; font-weight:600; color:var(--ink); }
.card .desc { font-size:12.5px; color:var(--ink2); margin:2px 0 0; }
.head { display:flex; justify-content:space-between; align-items:flex-start; gap:16px; flex-wrap:wrap; margin-bottom:8px; }
.legend { display:flex; gap:16px; flex-wrap:wrap; font-size:12.5px; color:var(--ink2); align-items:center; }
.legend span { display:inline-flex; align-items:center; gap:6px; white-space:nowrap; }
.key { width:18px; height:0; border-top:2px solid var(--ink2); display:inline-block; }
.key.dash { border-top-style:dashed; }
.chart { position:relative; touch-action:pan-y; }
.chart svg { display:block; width:100%; overflow:visible; }
.chart text { fill:var(--ink2); font-size:11.5px; font-variant-numeric:tabular-nums; }
.chart text.day { fill:var(--ink); font-weight:600; }
.chart text.note { fill:var(--ink); font-size:12px; font-weight:600; }
.chart .g { stroke:var(--line); stroke-width:1; } .chart .axis { stroke:var(--ink2); stroke-opacity:.45; stroke-width:1; }
.chart .ref { stroke:var(--ink2); stroke-width:1.5; stroke-dasharray:6 4; }
.chart .cross { stroke:var(--ink2); stroke-width:1; visibility:hidden; }
.chart .past { fill:var(--card); opacity:.45; pointer-events:none; }
.tip { position:absolute; top:8px; pointer-events:none; background:var(--card); border:1px solid var(--line);
  border-radius:10px; padding:8px 10px; font-size:12.5px; box-shadow:0 6px 20px rgba(0,0,0,.16); min-width:150px; z-index:2; }
.tip b { display:block; font-weight:600; margin-bottom:4px; }
.tip div { display:flex; justify-content:space-between; gap:14px; align-items:center; line-height:1.6; }
.tip div span:first-child { display:inline-flex; align-items:center; gap:6px; color:var(--ink2); }
.tip div span:last-child { font-variant-numeric:tabular-nums; font-weight:500; }

table { width:100%; border-collapse:collapse; font-size:13px; font-variant-numeric:tabular-nums; }
th { text-align:left; font-weight:500; color:var(--ink2); padding:6px 8px 6px 0; border-bottom:1px solid var(--line); }
td { padding:7px 8px 7px 0; border-bottom:1px solid var(--line); } tr:last-child td { border-bottom:0; }
td.num, th.num { text-align:right; padding-right:0; padding-left:8px; }
td.num + td:not(.num), th.num + th:not(.num) { padding-left:28px; }
details summary { cursor:pointer; font-size:16px; font-weight:600; list-style-position:outside; }
details[open] summary { margin-bottom:10px; }
.scroll { max-height:420px; overflow:auto; }
.empty { padding:64px 0; text-align:center; color:var(--ink2); }
@media (max-width:900px) { .top, .bottom { grid-template-columns:minmax(0,1fr); } .hero .value { font-size:36px; }
  .wrap { padding:12px 12px 40px; } }
`;

function ticks(min, max, count = 4) {
  const span = max - min || 1;
  const raw = span / count;
  const pow = Math.pow(10, Math.floor(Math.log10(raw)));
  const step = [1, 2, 2.5, 5, 10].map((m) => m * pow).find((s) => s >= raw);
  const out = [];
  for (let v = Math.floor(min / step) * step; v <= max + step * 1e-6; v += step) out.push(+v.toFixed(6));
  if (out[0] > min) out.unshift(+(out[0] - step).toFixed(6));
  if (out[out.length - 1] < max) out.push(+(out[out.length - 1] + step).toFixed(6));
  return out;
}

function pathOf(points, x, y, step) {
  let d = "", open = false, last = null;
  for (const [t, v] of points) {
    if (v == null || Number.isNaN(v)) { open = false; continue; }
    const px = x(t).toFixed(1), py = y(v).toFixed(1);
    if (!open) d += `M${px} ${py}`;
    else d += step ? `H${px}V${py}` : `L${px} ${py}`;
    open = true; last = [t, v];
  }
  return { d, last };
}

class EosCockpitPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._data = null; this._hist = {}; this._charts = {}; this._width = 0; this._liveKey = "";
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    this.toggleAttribute("dark", !!(hass.themes && hass.themes.darkMode));
    if (first && this.isConnected) this._start();
    else this._live();
  }
  set narrow(value) { this._narrow = value; }
  set panel(value) { this._panel = value; }

  connectedCallback() {
    this._observer = new ResizeObserver(() => {
      const width = this.clientWidth;
      if (Math.abs(width - this._width) > 8) { this._width = width; this._render(); }
    });
    this._observer.observe(this);
    if (this._hass) this._start();
  }
  disconnectedCallback() {
    clearInterval(this._timer); clearInterval(this._histTimer); this._timer = null;
    if (this._observer) this._observer.disconnect();
  }

  get t() { return TEXT[(this._hass && this._hass.language || "en").slice(0, 2)] || TEXT.en; }
  get locale() { return (this._hass && this._hass.language) || "en"; }

  _start() {
    if (this._timer) return;
    this._load();
    this._timer = setInterval(() => this._load(), 60e3);
    this._histTimer = setInterval(() => this._loadHistory(), 300e3);
  }

  async _load() {
    try {
      const data = await this._hass.callWS({ type: "eos_cockpit/data" });
      const firstData = !this._data;
      this._data = data; this._error = null;
      if (firstData) this._loadHistory();
    } catch (error) { this._error = (error && error.message) || String(error); }
    this._render();
  }

  /* Measured values since local midnight: 5 minute statistics, raw history where there are none. */
  async _loadHistory() {
    const e = this._data && this._data.entities;
    if (!e) return;
    const ids = [e.soc, e.pv, e.load].filter(Boolean);
    if (!ids.length) return;
    const start = new Date(); start.setHours(0, 0, 0, 0);
    const out = {};
    try {
      const stats = await this._hass.callWS({ type: "recorder/statistics_during_period", start_time: start.toISOString(),
        statistic_ids: ids, period: "5minute", types: ["mean"] });
      for (const id of ids) if (stats[id] && stats[id].length) out[id] = stats[id].map((r) => [+new Date(r.start) + 150e3, r.mean]);
    } catch (error) { /* fall through to history */ }
    const missing = ids.filter((id) => !out[id]);
    if (missing.length) {
      try {
        const raw = await this._hass.callWS({ type: "history/history_during_period", start_time: start.toISOString(),
          end_time: new Date().toISOString(), entity_ids: missing, minimal_response: true, no_attributes: true });
        for (const id of missing) {
          const bins = new Map();
          for (const row of raw[id] || []) {
            const value = parseFloat(row.s);
            if (Number.isNaN(value)) continue;
            const bin = Math.floor((row.lu * 1000) / 300e3);
            const b = bins.get(bin) || [0, 0]; b[0] += value; b[1] += 1; bins.set(bin, b);
          }
          out[id] = [...bins.entries()].sort((a, b) => a[0] - b[0]).map(([bin, b]) => [bin * 300e3 + 150e3, b[0] / b[1]]);
        }
      } catch (error) { /* no history: the charts show forecasts only */ }
    }
    this._hist = out;
    this._render();
  }

  /* ---------- helpers ---------- */
  _num(value, digits = 0) {
    return value == null || Number.isNaN(value) ? "–"
      : value.toLocaleString(this.locale, { minimumFractionDigits: digits, maximumFractionDigits: digits });
  }
  _power(watts) {
    if (watts == null) return "–";
    const a = Math.abs(watts);
    return a >= 1000 ? `${this._num(a / 1000, a >= 10000 ? 1 : 2)} kW` : `${this._num(a)} W`;
  }
  _clock(ms) { return new Date(ms).toLocaleTimeString(this.locale, { hour: "2-digit", minute: "2-digit" }); }
  _day(ms) { return new Date(ms).toLocaleDateString(this.locale, { weekday: "short", day: "2-digit", month: "2-digit" }); }
  _span(ms) {
    const m = Math.round(ms / 60e3), h = Math.floor(m / 60);
    return h ? `${h} ${this.t.hours}${m % 60 ? ` ${m % 60} ${this.t.minutes}` : ""}` : `${m} ${this.t.minutes}`;
  }
  /* Time of day, with the weekday when it is not today or not the day of the reference. */
  _when(ms, x, reference) {
    const day = (v) => new Date(v).toDateString();
    const other = reference == null ? day(ms) !== day(x.now) : day(ms) !== day(reference);
    return (other ? new Date(ms).toLocaleDateString(this.locale, { weekday: "short" }) + " " : "") + this._clock(ms);
  }
  _state(id) {
    const s = id && this._hass.states[id];
    if (!s) return null;
    const v = parseFloat(s.state);
    if (Number.isNaN(v)) return null;
    const unit = s.attributes.unit_of_measurement;
    return unit === "kW" ? v * 1000 : unit === "MW" ? v * 1e6 : v;
  }
  _factor(id) {
    const s = id && this._hass.states[id];
    const unit = s && s.attributes.unit_of_measurement;
    return unit === "kW" ? 1000 : unit === "MW" ? 1e6 : 1;
  }
  _liveValues() {
    const e = this._data.entities, sign = this._data.signs;
    const grid = this._state(e.grid), bat = this._state(e.battery), pv = this._state(e.pv), load = this._state(e.load);
    return {
      soc: this._state(e.soc), pv: pv == null ? null : Math.abs(pv), load: load == null ? null : Math.abs(load),
      grid: grid == null ? null : (sign.grid_import_positive ? grid : -grid),          // + import
      battery: bat == null ? null : (sign.battery_charge_positive ? bat : -bat),       // + charging
    };
  }

  _live() {
    if (!this._data || !this._data.ready) return;
    const v = this._liveValues();
    const key = [v.soc, v.pv, v.load, v.grid, v.battery, this._hass.states[this._data.entities.control]?.state,
      this._hass.states[this._data.entities.dry_run]?.state].join("|");
    if (key === this._liveKey) return;
    this._liveKey = key;
    const root = this.shadowRoot;
    const flow = root.getElementById("flow");
    if (flow) flow.innerHTML = this._flow(v);
    const soc = root.getElementById("soc-tile");
    if (soc) soc.innerHTML = this._socTile(v);
    const pills = root.getElementById("pills");
    if (pills) pills.innerHTML = this._pills();
    const controls = root.getElementById("controls");
    if (controls) controls.innerHTML = this._controls();
  }

  /* ---------- derived numbers ---------- */
  _derive() {
    const d = this._data, now = Date.now();
    const fc = d.forecast.map((r) => ({ t: +new Date(r.t), price: r.price == null ? null : r.price * 100, pv: r.pv_w, load: r.load_w }));
    const plan = d.series.map((r) => ({ ...r, t: +new Date(r.t) }));
    const step = plan.length > 1 ? plan[1].t - plan[0].t : 900e3;
    const midnight = new Date(); midnight.setHours(0, 0, 0, 0);
    const x0 = +midnight;
    const planEnd = plan.length ? plan[plan.length - 1].t + step : now + 24 * HOUR;
    const dayEnd = new Date(planEnd - 1); dayEnd.setHours(24, 0, 0, 0);
    const x1 = fc.length ? Math.min(+dayEnd, fc[fc.length - 1].t + 900e3) : planEnd;
    const ahead = fc.filter((r) => r.t + 900e3 > now && r.t < planEnd && r.price != null);
    const current = fc.filter((r) => r.t <= now).pop();
    let low = null, high = null;
    for (const r of ahead) { if (!low || r.price < low.price) low = r; if (!high || r.price > high.price) high = r; }
    const kwh = (rows, key, hours) => rows.reduce((sum, r) => sum + (r[key] || 0) * hours, 0) / 1000;
    const today = fc.filter((r) => r.t >= x0 && r.t < x0 + 24 * HOUR), tomorrow = fc.filter((r) => r.t >= x0 + 24 * HOUR);
    const pvHist = this._hist[d.entities.pv];
    const pvMeasured = pvHist ? pvHist.reduce((s, [, v]) => s + Math.abs(v || 0) * this._factor(d.entities.pv) * (5 / 60), 0) / 1000 : null;
    const sum = (key) => plan.reduce((s, r) => s + (r[key] || 0), 0) / 1000;
    const gridIn = sum("grid_in_wh"), gridOut = sum("grid_out_wh"), load = sum("load_wh");
    const segments = [];
    for (const r of plan) {
      const last = segments[segments.length - 1];
      if (last && last.mode === r.mode) last.end = r.t + step; else segments.push({ mode: r.mode, start: r.t, end: r.t + step });
    }
    return { now, fc, plan, step, x0, x1, planEnd, current, low, high, pvToday: kwh(today, "pv", 0.25), pvTomorrow: kwh(tomorrow, "pv", 0.25),
      pvMeasured, gridIn, gridOut, load, autarky: load > 0 ? Math.max(0, 1 - gridIn / load) : null, segments };
  }

  /* ---------- pieces ---------- */
  _pills() {
    const d = this._data, t = this.t, e = d.entities;
    const problem = d.problems[0];
    const tone = !problem ? "good" : (problem.startsWith("soc") ? "warn" : "crit");
    const control = e.control ? this._hass.states[e.control]?.state === "on" : d.control;
    const dry = e.dry_run ? this._hass.states[e.dry_run]?.state === "on" : d.dry_run;
    const effect = !control ? t.idle : dry ? t.simulated : t.live;
    return `
      <span class="pill"><i class="dot ${tone}"></i>${problem ? (t.status[problem] || problem) : t.status.ok}</span>
      <span class="pill muted">${d.generated_at ? `${t.plan_from} ${this._clock(+new Date(d.generated_at))}` : t.no_plan}</span>
      <span class="pill muted">${effect}</span>`;
  }

  _hero(x) {
    const d = this._data, t = this.t, c = d.command;
    if (!c) return `<div class="card hero"><p class="label">${t.now}</p><div class="value">–</div></div>`;
    const until = c.reason === "override" ? `${t.s.ov_active} ${t.until} ${this._clock(+new Date(c.until))}` : c.until && c.next_mode ? `${t.until} ${this._clock(+new Date(c.until))}${c.next_mode ? `, ${t.then} ${t.mode[c.next_mode]}` : ""}` : t.open_end;
    const target = c.power_w != null && c.mode !== "hold" ? ` · ${t.target} ${this._power(c.power_w)}` : "";
    const action = d.last_action && d.last_action !== "none" ? `<div class="sub">${t.last_action}: ${d.last_action}${d.last_action_at ? ` (${this._clock(+new Date(d.last_action_at))})` : ""}</div>` : "";
    return `<div class="card hero"><p class="label">${t.now}</p>
      <div class="value"><i class="swatch" style="background:var(--m-${c.mode});width:14px;height:14px"></i>${t.mode[c.mode] || c.mode}</div>
      <div class="sub">${until}${target}</div>${action}</div>`;
  }

  _socTile(v) {
    const b = this._data.battery, t = this.t;
    const kwh = v.soc != null && b.capacity_kwh ? `${this._num(v.soc / 100 * b.capacity_kwh, 1)} kWh` : "";
    const flow = v.battery == null || Math.abs(v.battery) < 20 ? "" : ` · ${v.battery > 0 ? "+" : "−"}${this._power(v.battery)}`;
    return `<p class="label">${t.soc}</p><div class="value">${this._num(v.soc)}<small>%</small></div>
      <div class="sub">${kwh}${flow}</div><div class="meter"><i style="width:${Math.max(0, Math.min(100, v.soc || 0))}%"></i></div>`;
  }

  _tiles(x, v) {
    const t = this.t, d = this._data;
    const tile = (label, value, unit, sub) => `<div class="card tile"><p class="label">${label}</p>
      <div class="value">${value}${unit ? `<small>${unit}</small>` : ""}</div><div class="sub">${sub || ""}</div></div>`;
    const price = x.current && x.current.price != null ? this._num(x.current.price, 1) : "–";
    const range = x.low && x.high ? `${t.low} ${this._num(x.low.price, 1)} ct ${t.at} ${this._clock(x.low.t)}<br>${t.high} ${this._num(x.high.price, 1)} ct ${t.at} ${this._clock(x.high.t)}` : "";
    const pvSub = `${x.pvMeasured != null ? `${this._num(x.pvMeasured, 1)} kWh ${t.measured}<br>` : ""}${t.tomorrow} ${this._num(x.pvTomorrow, 1)} kWh ${t.forecast}`;
    const cost = d.costs == null ? null : d.costs - (d.revenues || 0);
    const next = d.command && d.command.until && d.command.next_mode;
    return `<div class="card tile" id="soc-tile">${this._socTile(v)}</div>
      ${tile(t.price_now, price, "ct/kWh", range)}
      ${tile(t.pv_today, this._num(x.pvToday, 1), "kWh", pvSub)}
      ${tile(t.cost, cost == null ? "–" : this._num(cost, 2), "€", `${t.import} ${this._num(x.gridIn, 1)} kWh · ${t.export} ${this._num(x.gridOut, 1)} kWh${d.losses_wh == null ? "" : `<br>${t.losses} ${this._num(d.losses_wh / 1000, 1)} kWh`}`)}
      ${tile(t.autarky, x.autarky == null ? "–" : this._num(x.autarky * 100), "%", t.of_load)}
      ${tile(t.next, next ? this._clock(+new Date(d.command.until)) : t.none, "", next ? `<i class="swatch" style="background:var(--m-${d.command.next_mode})"></i>${t.mode[d.command.next_mode]}` : "")}`;
  }

  _flow(v) {
    const t = this.t, e = this._data.entities;
    const hub = [180, 165];
    const nodes = {
      pv: { at: [180, 48], color: "var(--pv)", label: t.pv, value: v.pv, icon: `<circle r="5"/><path d="M0-11v-4M0 11v4M-11 0h-4M11 0h4M-7.8-7.8l-2.8-2.8M7.8 7.8l2.8 2.8M-7.8 7.8l-2.8 2.8M7.8-7.8l2.8-2.8"/>` },
      grid: { at: [52, 165], color: "var(--grid)", label: t.grid, value: v.grid, icon: `<path d="M0-13l-6 26M0-13l6 26M-4.2 4h8.4M-2.6-3h5.2M-10-3h20M-9 13h18"/>` },
      house: { at: [308, 165], color: "var(--load)", label: t.house, value: v.load, icon: `<path d="M-11 0L0-10 11 0M-8-2v12h16V-2M-2.5 10V3h5v7"/>` },
      battery: { at: [180, 282], color: "var(--bat)", label: t.battery, value: v.battery,
        icon: `<rect x="-7" y="-11" width="14" height="23" rx="2.5"/><path d="M-3-14h6"/><rect x="-4" y="${(9 - 17 * Math.max(0, Math.min(100, v.soc || 0)) / 100).toFixed(1)}" width="8" height="${(17 * Math.max(0, Math.min(100, v.soc || 0)) / 100).toFixed(1)}" fill="var(--bat)" stroke="none"/>` },
    };
    /* direction: true = toward the hub */
    const dir = { pv: v.pv > 20 ? true : null, house: v.load > 20 ? false : null,
      grid: v.grid == null || Math.abs(v.grid) < 20 ? null : v.grid > 0,
      battery: v.battery == null || Math.abs(v.battery) < 20 ? null : v.battery < 0 };
    let svg = "";
    for (const [key, n] of Object.entries(nodes)) {
      const d = `M${n.at[0]} ${n.at[1]}L${hub[0]} ${hub[1]}`;
      svg += `<path class="wire" d="${d}"/>`;
      if (dir[key] != null) svg += `<path class="run${dir[key] ? "" : " rev"}" d="${d}" stroke="${n.color}"/>`;
    }
    svg += `<circle cx="${hub[0]}" cy="${hub[1]}" r="5" fill="var(--card)" stroke="var(--ink2)" stroke-width="2"/>`;
    for (const [key, n] of Object.entries(nodes)) {
      const [cx, cy] = n.at;
      const side = key === "grid" ? -1 : key === "house" ? 1 : 0;
      let note = "";
      if (key === "grid" && dir.grid != null) note = dir.grid ? t.import : t.export;
      if (key === "battery" && v.soc != null) note = `${this._num(v.soc)} %`;
      const tx = side ? cx : cx + 44, anchor = side ? "middle" : "start";
      const ty = side ? cy + 50 : cy - 8;
      svg += `<circle cx="${cx}" cy="${cy}" r="30" fill="var(--card)" stroke="${n.color}" stroke-width="2"/>
        <g transform="translate(${cx} ${cy})" fill="none" stroke="var(--ink)" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${n.icon}</g>
        <text class="k" x="${tx}" y="${ty}" text-anchor="${anchor}">${n.label}${note ? ` · ${note}` : ""}</text>
        <text class="v" x="${tx}" y="${ty + 19}" text-anchor="${anchor}">${this._power(n.value)}</text>`;
    }
    const missing = !e.pv && !e.load && !e.grid && !e.battery;
    return `<svg viewBox="0 0 360 330" role="img" aria-label="${t.flow}">${svg}</svg>${missing ? `<p class="hint">${t.flow_hint}</p>` : ""}`;
  }

  /* One chart. series: [{name, color, points:[[ms,value]], dash, area, step}] */
  _chart(id, cfg, x) {
    const W = Math.max(320, this._chartWidth), H = cfg.height, m = { l: 44, r: 14, t: 24, b: 26 + (cfg.strip ? 22 : 0) };
    const values = cfg.series.flatMap((s) => s.points.map((p) => p[1])).filter((v) => v != null && !Number.isNaN(v));
    let lo = cfg.min != null ? cfg.min : Math.min(...values), hi = cfg.max != null ? cfg.max : Math.max(...values);
    if (!values.length) { lo = 0; hi = 1; }
    if (hi - lo < 1e-9) hi = lo + 1;
    const yt = cfg.ticks || ticks(lo, hi, 4);
    lo = yt[0]; hi = yt[yt.length - 1];
    const px = (t) => m.l + (t - x.x0) / (x.x1 - x.x0) * (W - m.l - m.r);
    const py = (v) => m.t + (1 - (v - lo) / (hi - lo)) * (H - m.t - m.b);
    const base = H - m.b;
    let s = `<clipPath id="clip-${id}"><rect x="${m.l}" y="0" width="${W - m.l - m.r}" height="${H}"/></clipPath>`;
    for (const band of cfg.bands || []) {
      const a = Math.max(m.l, px(band.start)), b = Math.min(W - m.r, px(band.end));
      if (b > a) s += `<rect x="${a.toFixed(1)}" y="${m.t}" width="${(b - a).toFixed(1)}" height="${base - m.t}" fill="var(--m-${band.mode})" opacity=".14"/>`;
    }
    for (const v of yt) s += `<line class="g" x1="${m.l}" x2="${W - m.r}" y1="${py(v).toFixed(1)}" y2="${py(v).toFixed(1)}"/><text x="${m.l - 8}" y="${(py(v) + 4).toFixed(1)}" text-anchor="end">${this._num(v, cfg.digits || 0)}</text>`;
    const every = W < 620 ? 12 : 6;
    for (let t = x.x0; t <= x.x1 + 1; t += HOUR) {
      const h = new Date(t).getHours();
      if (h === 0) s += `<line class="g" x1="${px(t).toFixed(1)}" x2="${px(t).toFixed(1)}" y1="${m.t}" y2="${base}"/>`;
      if (h % every === 0 && t < x.x1) {
        const anchor = t === x.x0 ? "start" : "middle";
        s += h === 0 ? `<text class="day" x="${px(t).toFixed(1)}" y="${H - 6}" text-anchor="${anchor}">${this._day(t)}</text>`
          : `<text x="${px(t).toFixed(1)}" y="${H - 6}" text-anchor="middle">${this._clock(t)}</text>`;
      }
    }
    s += `<line class="axis" x1="${m.l}" x2="${W - m.r}" y1="${base}" y2="${base}"/>`;
    for (const ref of cfg.refs || []) {
      s += `<line class="ref" x1="${m.l}" x2="${W - m.r}" y1="${py(ref.value).toFixed(1)}" y2="${py(ref.value).toFixed(1)}"/>
        <text class="note" x="${W - m.r}" y="${(py(ref.value) - 6).toFixed(1)}" text-anchor="end">${ref.label}</text>`;
    }
    s += `<g clip-path="url(#clip-${id})">`;
    for (const ser of cfg.series) {
      const { d } = pathOf(ser.points, px, py, ser.step);
      if (!d) continue;
      if (ser.area) {
        const pts = ser.points.filter((p) => p[1] != null);
        s += `<path d="${d}L${px(pts[pts.length - 1][0]).toFixed(1)} ${base}L${px(pts[0][0]).toFixed(1)} ${base}Z" fill="${ser.color}" opacity=".1"/>`;
      }
      s += `<path d="${d}" fill="none" stroke="${ser.color}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"${ser.dash ? ' stroke-dasharray="5 5"' : ""}/>`;
    }
    s += "</g>";
    for (const mark of cfg.marks || []) {
      const cx = px(mark.t), cy = py(mark.value), right = cx > W - 90;
      s += `<circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="4.5" fill="${mark.color}" stroke="var(--card)" stroke-width="2"/>
        <text class="note" x="${(cx + (right ? -9 : 9)).toFixed(1)}" y="${(cy - 9).toFixed(1)}" text-anchor="${right ? "end" : "start"}">${mark.label}</text>`;
    }
    if (cfg.strip) {
      const y = base + 10;
      for (const seg of cfg.strip) {
        const a = px(seg.start) + 1, b = px(seg.end) - 1;
        if (b > a) s += `<rect x="${a.toFixed(1)}" y="${y}" width="${(b - a).toFixed(1)}" height="6" rx="3" fill="var(--m-${seg.mode})"><title>${this.t.mode[seg.mode]} ${this._clock(seg.start)}–${this._clock(seg.end)}</title></rect>`;
      }
    }
    const nx = px(x.now);
    s += `<line class="ref" x1="${nx.toFixed(1)}" x2="${nx.toFixed(1)}" y1="${m.t - 18}" y2="${base}"/>
      <text class="note" x="${(nx + 6).toFixed(1)}" y="${m.t - 8}">${this.t.now}</text>
      <line class="cross" x1="0" x2="0" y1="${m.t}" y2="${base}"/>`;
    this._charts[id] = { cfg, m, W, x0: x.x0, x1: x.x1 };
    return `<div class="chart" data-chart="${id}"><svg viewBox="0 0 ${W} ${H + (cfg.strip ? 0 : 0)}" height="${H}" role="img" aria-label="${cfg.label}">${s}</svg><div class="tip" hidden></div></div>`;
  }

  _legend(items, styles) {
    return `<div class="legend">${items.map(([name, color]) => `<span><i class="swatch" style="background:${color};margin:0"></i>${name}</span>`).join("")}
      ${styles ? `<span><i class="key"></i>${this.t.solid}</span><span><i class="key dash"></i>${this.t.dashed}</span>` : ""}</div>`;
  }

  _chartsHtml(x) {
    const t = this.t, d = this._data, e = d.entities;
    const bands = x.segments.filter((seg) => seg.mode !== "normal");
    const used = MODES.filter((mode) => x.segments.some((seg) => seg.mode === mode));
    const hist = (id, scale = 1, abs = false) => (this._hist[id] || []).map(([ms, v]) => [ms, v == null ? null : (abs ? Math.abs(v) : v) * scale]);
    const price = x.fc.map((r) => [r.t, r.price]);
    if (price.length) price.push([price[price.length - 1][0] + 900e3, price[price.length - 1][1]]);
    const marks = [];
    if (x.low && x.high && x.low !== x.high) {
      marks.push({ t: x.low.t, value: x.low.price, color: "var(--price)", label: `${this._num(x.low.price, 1)} ct`, below: true });
      marks.push({ t: x.high.t, value: x.high.price, color: "var(--price)", label: `${this._num(x.high.price, 1)} ct` });
    }
    const chartPrice = this._chart("price", { height: 210, digits: 0, label: t.chart_price, unit: "ct/kWh", tipDigits: 1,
      series: [{ name: t.price, color: "var(--price)", points: price, step: true }], marks, bands }, x);

    const pvF = x.fc.map((r) => [r.t, r.pv == null ? null : r.pv / 1000]), loadF = x.fc.map((r) => [r.t, r.load == null ? null : r.load / 1000]);
    const gridPlan = x.plan.map((r) => [r.t, r.grid_in_wh == null ? null : r.grid_in_wh / (x.step / HOUR) / 1000]);
    if (gridPlan.length) gridPlan.push([x.planEnd, gridPlan[gridPlan.length - 1][1]]);
    const power = [
      { name: `${t.pv} (${t.forecast})`, color: "var(--pv)", points: pvF, dash: true },
      { name: `${t.house} (${t.forecast})`, color: "var(--load)", points: loadF, dash: true },
      { name: t.grid_plan, color: "var(--grid)", points: gridPlan, dash: true, step: true },
    ];
    if (this._hist[e.pv]) power.unshift({ name: `${t.pv} (${t.measured})`, color: "var(--pv)", points: hist(e.pv, this._factor(e.pv) / 1000, true), area: true });
    if (this._hist[e.load]) power.splice(1, 0, { name: `${t.house} (${t.measured})`, color: "var(--load)", points: hist(e.load, this._factor(e.load) / 1000, true) });
    const chartPower = this._chart("power", { height: 250, min: 0, digits: 1, label: t.chart_power, unit: "kW", tipDigits: 2, series: power, bands }, x);

    const socPlan = x.plan.map((r) => [r.t, r.soc]);
    const soc = [{ name: `${t.soc} (${t.dashed})`, color: "var(--bat)", points: socPlan, dash: true }];
    if (this._hist[e.soc]) soc.unshift({ name: `${t.soc} (${t.measured})`, color: "var(--bat)", points: hist(e.soc), area: true });
    const refs = d.battery.min_soc ? [{ value: d.battery.min_soc, label: `${t.minimum} ${this._num(d.battery.min_soc)} %` }] : [];
    const chartSoc = this._chart("soc", { height: 240, min: 0, max: 100, ticks: [0, 25, 50, 75, 100], label: t.chart_soc, unit: "%", tipDigits: 0,
      series: soc, refs, strip: x.segments, bands }, x);

    return `<div class="charts">
      <div class="card"><div class="head"><div><h2>${t.chart_price}</h2><p class="desc">${t.chart_price_sub}${bands.length ? ". " + t.bands : ""}</p></div>
        ${bands.length ? this._legend(used.filter((mode) => mode !== "normal").map((mode) => [t.mode[mode], `var(--m-${mode})`])) : ""}</div>${chartPrice}</div>
      <div class="card"><div class="head"><div><h2>${t.chart_power}</h2><p class="desc">${t.chart_power_sub}</p></div>
        ${this._legend([[t.pv, "var(--pv)"], [t.house, "var(--load)"], [t.grid_plan, "var(--grid)"]], true)}</div>${chartPower}</div>
      <div class="card"><div class="head"><div><h2>${t.chart_soc}</h2><p class="desc">${t.chart_soc_sub}</p></div>
        ${this._legend([[t.soc, "var(--bat)"], ...used.map((mode) => [t.mode[mode], `var(--m-${mode})`])], true)}</div>${chartSoc}</div>
    </div>`;
  }

  _bottom(x) {
    const t = this.t;
    const priced = x.fc.filter((r) => r.price != null);
    const rows = x.segments.map((seg) => {
      const inside = priced.filter((r) => r.t >= seg.start && r.t < seg.end);
      const after = priced.filter((r) => r.t >= seg.end && r.t < x.planEnd);
      const avg = inside.length ? inside.reduce((sum, r) => sum + r.price, 0) / inside.length : null;
      const later = seg.mode !== "normal" && after.length ? `<div class="muted" style="font-size:12px">${t.later} ${this._num(Math.max(...after.map((r) => r.price)), 1)} ct</div>` : "";
      return `<tr><td>${this._when(seg.start, x)} – ${this._when(seg.end, x, seg.start)}</td>
      <td><i class="swatch" style="background:var(--m-${seg.mode})"></i>${t.mode[seg.mode] || seg.mode}</td>
      <td class="num">${avg == null ? "–" : this._num(avg, 1) + " ct"}${later}</td><td class="num">${this._span(seg.end - seg.start)}</td></tr>`;
    }).join("");
    const byTime = new Map(x.plan.map((r) => [r.t, r]));
    // One row per hour: energy is the sum of its quarter hours, the price their mean, state of charge and mode at its start.
    const byHour = new Map();
    for (const r of x.fc) {
      const start = r.t - (r.t % HOUR);
      if (start + HOUR > x.now && start < x.planEnd) byHour.set(start, [...(byHour.get(start) || []), r]);
    }
    const hours = [...byHour].map(([start, slots]) => {
      const p = byTime.get(start) || byTime.get(slots[0].t) || {};
      const kwh = (name) => slots.reduce((sum, r) => sum + (r[name] || 0), 0) / 4000;
      const prices = slots.map((r) => r.price).filter((v) => v != null);
      return `<tr><td>${this._day(start)} ${this._clock(start)}</td><td class="num">${prices.length ? this._num(prices.reduce((a, b) => a + b, 0) / prices.length, 1) : "–"}</td><td class="num">${this._num(kwh("pv"), 2)}</td>
        <td class="num">${this._num(kwh("load"), 2)}</td><td class="num">${p.soc == null ? "–" : this._num(p.soc)}</td><td>${p.mode ? t.mode[p.mode] : "–"}</td></tr>`;
    }).join("");
    return { schedule: `<div class="card"><div class="head"><h2>${t.schedule}</h2></div>
        <table><thead><tr><th>${t.time}</th><th>${t.mode_col}</th><th class="num">${t.avg_price}</th><th class="num">${t.duration}</th></tr></thead><tbody>${rows}</tbody></table></div>`, table: `<div class="card"><details><summary>${t.table}</summary><div class="scroll"><table><thead><tr><th>${t.time}</th><th class="num">${t.price} ct</th>
        <th class="num">${t.pv} kWh</th><th class="num">${t.load} kWh</th><th class="num">${t.soc} %</th><th>${t.mode_col}</th></tr></thead><tbody>${hours}</tbody></table></div></details></div>` };
  }

  /* Price as a strip (one hue, pale to strong) above the planned mode, on one time axis. */
  _timeline(x) {
    const t = this.t, W = Math.max(320, this._chartWidth), L = 0, R = 0;
    const t0 = Math.floor((x.now - HOUR) / HOUR) * HOUR, t1 = x.planEnd;
    const px = (ms) => L + (Math.max(t0, Math.min(t1, ms)) - t0) / (t1 - t0) * (W - L - R);
    const cells = x.fc.filter((r) => r.price != null && r.t + 900e3 > t0 && r.t < t1);
    const low = Math.min(...cells.map((r) => r.price)), high = Math.max(...cells.map((r) => r.price));
    let svg = `<text class="row" x="0" y="11">${t.row_price}</text>`;
    for (const r of cells) {
      const a = px(r.t), b = px(r.t + 900e3);
      svg += `<rect x="${a.toFixed(1)}" y="18" width="${Math.max(1, b - a - 1).toFixed(1)}" height="16" rx="2" fill="var(--price)" opacity="${(0.15 + 0.85 * (high > low ? (r.price - low) / (high - low) : 0.5)).toFixed(2)}"><title>${this._day(r.t)} ${this._clock(r.t)}: ${this._num(r.price, 1)} ct/kWh</title></rect>`;
    }
    svg += `<text class="row" x="0" y="57">${t.row_battery}</text>`;
    for (const seg of x.segments) {
      const a = px(seg.start), b = px(seg.end);
      if (b - a < 1) continue;
      svg += `<rect x="${(a + 1).toFixed(1)}" y="64" width="${Math.max(1, b - a - 2).toFixed(1)}" height="30" rx="6" fill="var(--m-${seg.mode})" opacity="${seg.mode === "normal" ? 0.4 : 0.6}"><title>${t.mode[seg.mode]} ${this._clock(seg.start)}–${this._clock(seg.end)}</title></rect>`;
      if (b - a > 150) svg += `<text class="seg" x="${(a + 12).toFixed(1)}" y="83">${t.mode[seg.mode]}</text>`;
    }
    const every = W < 620 ? 4 : 2;
    for (let ms = Math.ceil(t0 / HOUR) * HOUR; ms < t1; ms += HOUR) {
      const hour = new Date(ms).getHours();
      if (hour === 0) svg += `<line x1="${px(ms).toFixed(1)}" x2="${px(ms).toFixed(1)}" y1="14" y2="100" stroke="var(--ink2)" stroke-opacity=".5"/>${Math.abs(px(ms) - px(x.now)) < 90 ? "" : px(ms) > W - 90 ? `<text class="day" x="${(px(ms) - 5).toFixed(1)}" y="128" text-anchor="end">${this._day(ms)}</text>` : `<text class="day" x="${(px(ms) + 5).toFixed(1)}" y="128">${this._day(ms)}</text>`}`;
      if (hour % every === 0) svg += `<text x="${px(ms).toFixed(1)}" y="113" text-anchor="middle">${String(hour).padStart(2, "0")}</text>`;
    }
    const nx = px(x.now);
    svg += `<line x1="${nx.toFixed(1)}" x2="${nx.toFixed(1)}" y1="12" y2="100" stroke="var(--ink)" stroke-width="1.5"/><text class="day" x="${(nx + 5).toFixed(1)}" y="128">${t.now}</text>`;
    const used = MODES.filter((mode) => x.segments.some((seg) => seg.mode === mode));
    return `<div class="card timeline"><div class="head"><h2>${t.timeline}</h2>
      <div class="legend"><span><i class="ramp"></i>${t.timeline_price} (${this._num(low, 1)} ct), ${t.timeline_dear} (${this._num(high, 1)} ct)</span>
      ${used.map((mode) => `<span><i class="swatch" style="background:var(--m-${mode});margin:0"></i>${t.mode[mode]}</span>`).join("")}</div></div>
      <svg viewBox="0 0 ${W} 134" height="134" role="img" aria-label="${t.timeline}">${svg}</svg></div>`;
  }

  _controls() {
    const d = this._data, t = this.t, e = d.entities;
    const control = e.control ? this._hass.states[e.control]?.state === "on" : d.control;
    const dry = e.dry_run ? this._hass.states[e.dry_run]?.state === "on" : d.dry_run;
    const effect = !control ? t.idle : dry ? t.simulated : t.live;
    const tone = !control ? "" : dry ? "warn" : "good";
    return `<div class="rowline"><div><b>${t.control}</b><p>${t.control_desc}</p></div><button class="sw" data-toggle="control" aria-pressed="${control}" aria-label="${t.control}"></button></div>
      <div class="rowline"><div><b>${t.dry_run}</b><p>${t.dry_desc}</p></div><button class="sw" data-toggle="dry_run" aria-pressed="${dry}" aria-label="${t.dry_run}"></button></div>
      <div class="rowline"><div><b>${t.effect_now}</b></div><span class="pill"><i class="dot ${tone}"></i>${effect}</span></div>`;
  }

  /* ---------- log tab ---------- */
  async _loadLog() {
    try { this._log = (await this._hass.callWS({ type: "eos_cockpit/log" })).entries; this._logError = null; }
    catch (error) { this._logError = (error && error.message) || String(error); }
    const box = this.shadowRoot.getElementById("log");
    if (box) {
      const open = [...box.querySelectorAll("details[open]")].map((el) => el.dataset.id);
      box.innerHTML = this._logRows();
      for (const id of open) { const el = box.querySelector(`details[data-id="${id}"]`); if (el) el.open = true; }
    }
  }

  _logText(e) {
    const t = this.t, L = t.log, d = e.data || {};
    const command = () => `${t.mode[d.mode] || d.mode}${d.power_w != null && d.mode !== "hold" && d.mode !== "normal" ? ` ${this._power(d.power_w)}` : ""}`;
    switch (e.code) {
      case "plan": {
        const changes = (d.steps || []).slice(1).map((step) => `${this._clock(+new Date(step.t))} ${t.mode[EOS_MODES[step.mode]] || step.mode}`);
        return `${L.plan}: ${changes.length ? changes.join(" → ") : L.steady}${d.costs != null ? ` · ${L.costs} ${this._num(d.costs, 2)} €` : ""}`;
      }
      case "solcast": return `${L.solcast}: ${Object.entries(d.days || {}).map(([day, kwh]) => `${day.slice(8)}.${day.slice(5, 7)}. ${this._num(kwh, 1)} kWh`).join(", ")}`;
      case "dry_run": return `${L.dry_run}: ${command()} (${L.reasons[d.reason] || t.status[d.reason] || d.reason})`;
      case "applied": return `${L.applied}: ${command()} (${L.reasons[d.reason] || t.status[d.reason] || d.reason})`;
      case "override": return d.ended ? L.override_off : `${L.override_on}: ${command()} ${t.until} ${this._clock(+new Date(d.until))}`;
      case "problem": return t.status[d.problem] || d.problem;
      case "eos_error": case "solcast_error": case "switch_error": return `${L[e.code]}: ${d.text || ""}`;
      default: return typeof L[e.code] === "function" ? L[e.code](d) : e.code;
    }
  }

  _logRows() {
    const L = this.t.log;
    if (this._logError) return `<p class="note crit">${esc(this._logError)}</p>`;
    if (!this._log) return `<p class="note">${this.t.loading}</p>`;
    const filter = this._logFilter || "all";
    const rows = this._log.filter((e) => filter === "all" || e.kind === filter);
    if (!rows.length) return `<p class="note">${L.empty}</p>`;
    const icon = { out: "M3 8h9M8 4l4 4-4 4", in: "M13 8H4M8 4 4 8l4 4", switch: "M8 2v6M4.5 4.5a5 5 0 1 0 7 0", error: "M8 2 1.5 13.5h13zM8 6.5v3.5M8 12v.5" };
    const stamp = (iso) => { const ms = +new Date(iso); return `${this._day(ms)} ${new Date(ms).toLocaleTimeString(this.locale, { hour: "2-digit", minute: "2-digit", second: "2-digit" })}`; };
    return rows.map((e) => `<div class="logrow"><time>${stamp(e.t)}</time>
      <span class="kind k-${e.kind}"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${icon[e.kind] || ""}"/></svg><span>${L.kinds[e.kind] || e.kind}</span></span>
      <div>${esc(this._logText(e))}${e.count > 1 ? `<span class="rep">${e.count} ${L.times} ${stamp(e.first)}</span>` : ""}
        <details data-id="${e.id}"><summary>${L.details}</summary><pre>${esc(JSON.stringify(e.data, null, 2))}</pre></details></div></div>`).join("");
  }

  _logTab() {
    const L = this.t.log, filter = this._logFilter || "all";
    this._loadLog();
    const chip = (name, label) => `<button type="button" data-logfilter="${name}" aria-pressed="${name === filter}">${label}</button>`;
    return `<div class="card"><div class="head"><div><h2>${L.title}</h2><p class="desc">${L.desc}</p></div>
      <div class="chips seg">${chip("all", L.all)}${Object.entries(L.kinds).map(([name, label]) => chip(name, label)).join("")}
        <button class="ghost" type="button" data-logfilter="refresh">${L.refresh}</button></div></div>
      <div id="log">${this._logRows()}</div></div>`;
  }

  /* ---------- settings tab ---------- */
  async _loadSettings(keepMessage) {
    this._setLoading = true;
    try {
      try { await this._hass.loadBackendTranslation?.("options", "eos_cockpit"); } catch (error) { /* labels fall back to keys */ }
      const s = await this._hass.callWS({ type: "eos_cockpit/settings" });
      const f = JSON.parse(JSON.stringify(s.values));
      f.planes = f.planes && f.planes.length ? f.planes : [{ name: "PV 1", tilt: 30, azimuth: 180 }];
      f.driver = f.driver || "none";
      f.driver_options = { ...(f.driver_options || {}) };
      for (const key of ["grid_positive_import", "battery_positive_charging"]) if (f[key] == null) f[key] = true;
      for (const [key, fallback] of [["max_plan_age_min", 30], ["reassert_min", 15], ["price_provider", "tibber"],
        ["load_source", "profile"], ["weather_provider", "ClearOutside"], ["pv_provider", "PVForecastAkkudoktor"]]) if (f[key] == null) f[key] = fallback;
      this._set = s; this._form = f; this._setError = null; this._dirty = false;
    } catch (error) { this._setError = (error && error.message) || String(error); }
    this._setLoading = false;
    if (!keepMessage) this._setMsg = null;
    this._renderSettings();
  }

  _renderSettings() {
    const box = this.shadowRoot.getElementById("settings-form");
    if (box) box.innerHTML = this._formHtml();
  }

  _entityOptions(value, domain, deviceClass) {
    const domains = [].concat(domain || []);
    const rows = Object.entries(this._hass.states)
      .filter(([id, st]) => (!domains.length || domains.includes(id.split(".")[0])) && (!deviceClass || st.attributes.device_class === deviceClass))
      .map(([id, st]) => [id, `${st.attributes.friendly_name || id} (${id})`]).sort((a, b) => a[1].localeCompare(b[1]));
    if (value && !rows.some(([id]) => id === value)) rows.unshift([value, value]);
    return `<option value="">${this.t.s.none}</option>` + rows.map(([id, name]) => `<option value="${esc(id)}" ${id === value ? "selected" : ""}>${esc(name)}</option>`).join("");
  }

  _field(key, kind, o = {}) {
    const t = this.t.s, [label, help] = o.text || t.f[key] || [key, ""];
    const value = o.value !== undefined ? o.value : this._form[key];
    const attr = o.attr || `data-key="${key}"`;
    let input;
    if (kind === "number") input = `<span class="inp"><input type="number" ${attr} value="${value ?? ""}" step="${o.step ?? "any"}"${o.min != null ? ` min="${o.min}"` : ""}${o.max != null ? ` max="${o.max}"` : ""} inputmode="decimal">${o.unit ? `<em>${o.unit}</em>` : ""}</span>`;
    else if (kind === "select") input = `<select ${attr}${o.rerender ? " data-rerender" : ""}>${o.options.map(([v, l]) => `<option value="${esc(v)}" ${String(v) === String(value ?? "") ? "selected" : ""}>${esc(l)}</option>`).join("")}</select>`;
    else if (kind === "entity") input = `<select ${attr}>${this._entityOptions(value, o.domain, o.device_class)}</select>`;
    else if (kind === "bool") input = `<button class="sw" type="button" ${attr} data-bool aria-pressed="${!!value}" aria-label="${esc(label)}"></button>`;
    else if (kind === "secret") input = `<input type="password" ${attr} value="" autocomplete="new-password" placeholder="${o.has ? esc(t.kept) : ""}">`;
    else input = `<input type="text" ${attr} value="${esc(value ?? "")}">`;
    return `<label class="fld${kind === "bool" ? " inline" : ""}${o.wide ? " wide" : ""}"><span class="lab">${label}</span>${input}${help ? `<small>${help}</small>` : ""}</label>`;
  }

  _driverField(field) {
    const name = field.name, sel = field.selector || {}, value = this._form.driver_options[name] ?? field.default ?? "";
    const label = this._hass.localize?.(`component.eos_cockpit.options.step.driver_options.data.${name}`) || name;
    const o = { text: [label + (field.required ? " *" : ""), ""], value, attr: `data-dkey="${name}"` };
    if (sel.entity) return this._field(name, "entity", { ...o, domain: sel.entity.domain });
    if (sel.number) return this._field(name, "number", { ...o, min: sel.number.min, max: sel.number.max, step: sel.number.step, unit: sel.number.unit_of_measurement });
    if (sel.boolean) return this._field(name, "bool", o);
    return this._field(name, "text", o);
  }

  _formHtml() {
    const t = this.t.s, f = this._form, s = this._set;
    if (this._setError) return `<div class="card empty">${t.load_error}: ${esc(this._setError)}</div>`;
    if (!f) return `<div class="card empty">${this.t.loading}</div>`;
    const sec = (id, body, note) => `<section class="card"><div class="head"><div><h2>${t.sec[id][0]}</h2><p class="desc">${t.sec[id][1]}</p></div></div>${note || ""}<div class="grid">${body}</div></section>`;
    const F = (key, kind, o) => this._field(key, kind, o);
    const planes = f.planes.map((p, i) => `<div class="plane">${["name", "kwp", "tilt", "azimuth", "inverter_w"].map((k) =>
      this._field("plane_" + k, k === "name" ? "text" : "number", { value: p[k], attr: `data-plane="${i}" data-field="${k}"`,
        unit: { kwp: "kWp", tilt: "°", azimuth: "°", inverter_w: "W" }[k], min: 0 })).join("")}
      ${f.planes.length > 1 ? `<button class="ghost" type="button" data-act="del-plane" data-i="${i}">${t.remove}</button>` : ""}</div>`).join("");
    const opt = (obj) => Object.entries(obj);
    const battery = s.batteries.length ? F("resource_id", "select", { options: [...new Set([...s.batteries, f.resource_id].filter(Boolean))].map((id) => [id, id]) }) : F("resource_id", "text");
    const forms = s.driver_forms || {};
    const html = [
      sec("conn", F("eos_url", "text", { wide: true }), s.eos_error ? `<p class="note crit">${t.eos_down}: ${esc(s.eos_error)}</p>` : ""),
      sec("location", F("latitude", "number", { min: -90, max: 90, unit: "°" }) + F("longitude", "number", { min: -180, max: 180, unit: "°" }) + F("timezone", "text")),
      sec("pv", `${planes}<button class="ghost wide" type="button" data-act="add-plane">+ ${t.add_plane}</button>`
        + F("pv_provider", "select", { options: opt(t.pv_providers), rerender: true })
        + (f.pv_provider === "PVForecastImport" ? F("solcast_api_key", "secret", { has: s.has.solcast_api_key }) + F("solcast_site_id", "text") : "")),
      sec("price", F("price_provider", "select", { options: opt(t.price_providers), rerender: true })
        + (f.price_provider === "fixed" ? F("fixed_price_ct", "number", { min: 0, unit: "ct/kWh" }) : F("tibber_token", "secret", { has: s.has.tibber_token }))
        + F("feed_in_ct", "number", { min: 0, unit: "ct/kWh" })),
      sec("load", F("load_source", "select", { options: opt(t.load_sources) }) + F("year_kwh", "number", { min: 100, unit: "kWh" })
        + F("weather_provider", "select", { options: ["ClearOutside", "BrightSky", "OpenMeteo"].map((n) => [n, n]) })),
      sec("battery", battery + F("soc_entity", "entity", { domain: "sensor", device_class: "battery" })
        + F("capacity_kwh", "number", { min: 0.1, unit: "kWh" }) + F("max_charge_w", "number", { min: 0, step: 100, unit: "W" })
        + F("max_discharge_w", "number", { min: 0, step: 100, unit: "W" }) + F("charge_efficiency_pct", "number", { min: 50, max: 100, step: 0.1, unit: "%" })
        + F("discharge_efficiency_pct", "number", { min: 50, max: 100, step: 0.1, unit: "%" }) + F("min_soc", "number", { min: 0, max: 100, step: 1, unit: "%" })
        + F("max_soc", "number", { min: 0, max: 100, step: 1, unit: "%" }) + F("storage_cost_ct", "number", { min: 0, unit: "ct/kWh" })),
      sec("inverter", F("inverter_power_w", "number", { min: 0, step: 100, unit: "W" }) + F("ac_charge_power_w", "number", { min: 0, step: 100, unit: "W" })
        + F("import_limit_w", "number", { min: 0, step: 100, unit: "W" }) + F("export_limit_w", "number", { min: 0, step: 100, unit: "W" })),
      sec("planning", F("horizon_hours", "number", { min: 6, max: 72, step: 1, unit: "h" }) + F("plan_every_min", "number", { min: 1, max: 60, step: 1, unit: "min" })
        + F("max_plan_age_min", "number", { min: 5, max: 240, step: 5, unit: "min" }) + F("reassert_min", "number", { min: 5, max: 240, step: 5, unit: "min" })),
      sec("meas", ["pv_power_entity", "load_power_entity", "grid_power_entity", "battery_power_entity"].map((k) => F(k, "entity", { domain: "sensor", device_class: "power" })).join("")
        + F("grid_positive_import", "bool") + F("battery_positive_charging", "bool")),
      sec("driver", F("driver", "select", { options: Object.keys(forms).map((n) => [n, this.t.drivers[n] || n]), rerender: true, wide: true })
        + (forms[f.driver] || []).map((field) => this._driverField(field)).join(""), f.driver === "script" ? `<p class="note">${t.script_note}</p>` : ""),
    ].join("");
    const msg = this._setMsg ? `<span class="pill"><i class="dot ${this._setMsg[0]}"></i>${esc(this._setMsg[1])}</span>` : this._dirty ? `<span class="pill muted">${t.unsaved}</span>` : "";
    return `${html}<div class="savebar">${msg}<button class="ghost" type="button" data-act="discard"${this._saving ? " disabled" : ""}>${t.discard}</button>
      <button class="cta" type="button" data-act="save"${this._saving ? " disabled" : ""}>${this._saving ? t.saving : t.save}</button></div>`;
  }

  _formInput(event, changed) {
    const el = event.target;
    if (!el || !el.closest) return;
    if (el.dataset.ov) { this._ov[el.dataset.ov] = el.value === "" ? null : parseFloat(el.value); return; }
    if (!this._form || !el.closest("#settings-form") || el.hasAttribute("data-bool")) return;
    const value = el.type === "number" ? (el.value === "" ? null : parseFloat(el.value)) : el.value;
    if (el.dataset.key) this._form[el.dataset.key] = value;
    else if (el.dataset.plane) this._form.planes[+el.dataset.plane][el.dataset.field] = value;
    else if (el.dataset.dkey) this._form.driver_options[el.dataset.dkey] = value;
    else return;
    const wasDirty = this._dirty;
    this._dirty = true;
    if (changed && el.dataset.key === "driver") this._form.driver_options = {};
    if ((changed && el.hasAttribute("data-rerender")) || (!wasDirty && changed)) this._renderSettings();
  }

  _act(el) {
    const act = el.dataset.act, f = this._form;
    if (act === "add-plane") f.planes.push({ name: `PV ${f.planes.length + 1}`, tilt: 30, azimuth: 180 });
    else if (act === "del-plane") f.planes.splice(+el.dataset.i, 1);
    else if (act === "discard") return this._loadSettings();
    else if (act === "save") return this._save();
    else if (act === "ov-mode") { this._ov.mode = el.dataset.mode; return this._renderOverride(true); }
    else if (act === "ov-start") return this._override(true);
    else if (act === "ov-stop") return this._override(false);
    else return;
    this._dirty = true;
    this._renderSettings();
  }

  async _save() {
    const t = this.t.s, f = this._form;
    const bad = f.planes.find((p) => [p.kwp, p.tilt, p.azimuth].some((n) => n == null || Number.isNaN(n)));
    if (bad) { this._setMsg = ["crit", t.plane_incomplete]; return this._renderSettings(); }
    const options = {};
    for (const field of (this._set.driver_forms || {})[f.driver] || []) {
      const value = f.driver_options[field.name] ?? field.default;
      if (value != null && value !== "") options[field.name] = value;
    }
    this._saving = true; this._setMsg = null; this._renderSettings();
    try {
      const result = await this._hass.callWS({ type: "eos_cockpit/save", values: { ...f, driver_options: options } });
      this._setMsg = ["good", result.written.length ? `${t.saved}: ${result.written.length} ${t.saved_values}` : t.saved_nothing];
      this._saving = false;
      setTimeout(() => { this._loadSettings(true); this._load(); }, 3000);  // the entry reloads after a save
    } catch (error) {
      const text = error && error.code === "missing" ? `${t.missing}: ${String(error.message).split(",").map((k) => (t.f[k] || [k])[0]).join(", ")}` : `${t.error}: ${(error && error.message) || error}`;
      this._setMsg = ["crit", text]; this._saving = false;
    }
    this._renderSettings();
  }

  /* ---------- override: force a mode for a while ---------- */
  _overrideHtml() {
    const t = this.t.s, d = this._data, o = d.override;
    const ov = this._ov || (this._ov = { mode: "charge", power: d.battery.max_charge_w || 3000, minutes: 60 });
    const active = o && o.mode && +new Date(o.until) > Date.now();
    const dry = d.entities.dry_run ? this._hass.states[d.entities.dry_run]?.state === "on" : d.dry_run;
    const state = active
      ? `<div class="rowline"><span class="pill"><i class="dot warn"></i>${t.ov_active}: ${this.t.mode[o.mode]}${o.power_w != null && (o.mode === "charge" || o.mode === "export") ? ` · ${this._power(o.power_w)}` : ""} · ${this.t.until} ${this._clock(+new Date(o.until))}</span>
          <button class="ghost" type="button" data-act="ov-stop">${t.ov_stop}</button></div>` : "";
    const needsPower = ov.mode === "charge" || ov.mode === "export";
    const durations = [15, 30, 60, 120, 180, 240, 360, 480, 720];
    const label = (m) => m < 60 ? `${m} min` : `${m / 60} h`;
    return `${state}<div class="ovform">
      <div class="seg" role="group" aria-label="${this.t.mode_col}">${MODES.map((m) => `<button type="button" data-act="ov-mode" data-mode="${m}" aria-pressed="${m === ov.mode}"><i class="swatch" style="background:var(--m-${m})"></i>${this.t.mode[m]}</button>`).join("")}</div>
      <p class="note">${t.ov_modes[ov.mode]}</p>
      <div class="grid">
        ${needsPower ? `<label class="fld"><span class="lab">${t.ov_power}</span><span class="inp"><input type="number" data-ov="power" value="${ov.power ?? ""}" min="0" step="100" inputmode="decimal"><em>W</em></span></label>` : ""}
        <label class="fld"><span class="lab">${t.ov_duration}</span><select data-ov="minutes">${durations.map((m) => `<option value="${m}" ${m === ov.minutes ? "selected" : ""}>${label(m)}</option>`).join("")}</select></label>
      </div>
      <div class="rowline"><p>${dry ? t.ov_dry : t.ov_live}</p><button class="cta" type="button" data-act="ov-start">${active ? t.ov_replace : t.ov_start}</button></div></div>`;
  }

  _renderOverride(force) {
    const root = this.shadowRoot, box = root.getElementById("override");
    if (box && (force || !box.contains(root.activeElement))) box.innerHTML = this._overrideHtml();
  }

  async _override(start) {
    const t = this.t.s, d = this._data, ov = this._ov;
    const dry = d.entities.dry_run ? this._hass.states[d.entities.dry_run]?.state === "on" : d.dry_run;
    if (start && !dry && !confirm(t.ov_confirm)) return;
    const msg = { type: "eos_cockpit/override" };
    if (start) {
      msg.mode = ov.mode; msg.minutes = ov.minutes || 60;
      if ((ov.mode === "charge" || ov.mode === "export") && ov.power != null) msg.power_w = ov.power;
    }
    try { const result = await this._hass.callWS(msg); this._data.override = result.override; }
    catch (error) { alert(`${t.error}: ${(error && error.message) || error}`); }
    this._renderOverride(true);
    setTimeout(() => this._load(), 1500);
  }

  _settings() {
    const t = this.t;
    if (!this._set && !this._setLoading && !this._setError) this._loadSettings();
    return `<div class="two">
      <div class="card"><div class="head"><div><h2>${t.control_title}</h2><p class="desc">${t.s.control_desc}</p></div></div><div class="rows" id="controls">${this._controls()}</div></div>
      <div class="card"><div class="head"><div><h2>${t.s.ov_title}</h2><p class="desc">${t.s.ov_desc}</p></div></div><div id="override">${this._overrideHtml()}</div></div>
    </div><div id="settings-form" class="stack">${this._formHtml()}</div>`;
  }

  _render() {
    if (!this._hass) return;
    const root = this.shadowRoot, t = this.t;
    const open = root.querySelector("details")?.open;
    const menu = `<ha-menu-button></ha-menu-button>`;
    if (!this._data || !this._data.ready) {
      root.innerHTML = `<style>${STYLE}</style><div class="wrap"><header>${menu}<h1>${t.title}</h1></header>
        <div class="card empty">${this._error || t.loading}</div></div>`;
      this._wire();
      return;
    }
    const wrapWidth = Math.min(1500, this.clientWidth || 1200) - (this.clientWidth <= 900 ? 24 : 40);
    this._chartWidth = wrapWidth - 42;
    this._charts = {};
    const x = this._derive(), v = this._liveValues();
    const tab = this._tab || "overview";
    if (tab === "log" && root.getElementById("log")) { this._liveKey = ""; this._live(); this._loadLog(); return; }  // keeps open details
    if (tab === "settings" && root.getElementById("settings-form")) {  // keep the form the user is typing in
      this._liveKey = ""; this._live(); this._renderOverride();
      return;
    }
    let body;
    if (tab === "forecast") body = `${this._chartsHtml(x)}${this._bottom(x).table}`;
    else if (tab === "settings") body = this._settings();
    else if (tab === "log") body = this._logTab();
    else body = `<div class="top"><div class="left">${this._hero(x)}<div class="tiles">${this._tiles(x, v)}</div></div>
        <div class="card flow"><div class="head"><h2>${t.flow}</h2></div><div id="flow">${this._flow(v)}</div></div></div>
      ${this._timeline(x)}${this._bottom(x).schedule}`;
    root.innerHTML = `<style>${STYLE}</style><div class="wrap">
      <header>${menu}<h1>${t.title}</h1><div id="pills" style="display:contents">${this._pills()}</div></header>
      <nav role="tablist">${["overview", "forecast", "log", "settings"].map((name) => `<button role="tab" data-tab="${name}" aria-selected="${name === tab}">${t.tabs[name]}</button>`).join("")}</nav>
      <div class="stack">${body}</div></div>`;
    if (open && root.querySelector("details")) root.querySelector("details").open = true;
    this._liveKey = "";
    this._wire();
  }

  _wire() {
    const root = this.shadowRoot;
    const menu = root.querySelector("ha-menu-button");
    if (menu) { menu.hass = this._hass; menu.narrow = this._narrow; }
    if (!this._wired) {
      this._wired = true;
      root.addEventListener("click", (event) => {
        const button = event.target.closest("[data-toggle]");
        if (button) this._toggle(button.dataset.toggle);
        const tab = event.target.closest("[data-tab]");
        if (tab) { this._tab = tab.dataset.tab; this._render(); }
        const nav = event.target.closest("[data-nav]");
        if (nav) { history.pushState(null, "", nav.dataset.nav); window.dispatchEvent(new CustomEvent("location-changed")); }
        const flag = event.target.closest("[data-bool]");
        if (flag && this._form) {
          event.preventDefault();
          const on = flag.getAttribute("aria-pressed") !== "true";
          if (flag.dataset.key) this._form[flag.dataset.key] = on; else this._form.driver_options[flag.dataset.dkey] = on;
          flag.setAttribute("aria-pressed", on); this._dirty = true;
        }
        const chip = event.target.closest("[data-logfilter]");
        if (chip) {
          if (chip.dataset.logfilter !== "refresh") {
            this._logFilter = chip.dataset.logfilter;
            for (const el of root.querySelectorAll("[data-logfilter]")) el.setAttribute("aria-pressed", el.dataset.logfilter === this._logFilter);
          }
          this._loadLog();
        }
        const act = event.target.closest("[data-act]");
        if (act && !act.disabled) this._act(act);
      });
      root.addEventListener("input", (event) => this._formInput(event, false));
      root.addEventListener("change", (event) => this._formInput(event, true));
      root.addEventListener("pointermove", (event) => this._hover(event));
      this.addEventListener("mouseleave", () => this._hover(null));
    }
  }

  _toggle(which) {
    const e = this._data.entities, id = e[which];
    if (!id) return;
    const isOn = (key) => this._hass.states[e[key]]?.state === "on";
    const turnOn = !isOn(which);
    if (which === "dry_run" && !turnOn && isOn("control") && !confirm(this.t.confirm_live)) return;
    if (which === "control" && turnOn && !isOn("dry_run") && !confirm(this.t.confirm_control)) return;
    this._hass.callService("switch", turnOn ? "turn_on" : "turn_off", { entity_id: id });
  }

  _hover(event) {
    const root = this.shadowRoot;
    const host = event && event.target.closest && event.target.closest(".chart");
    for (const el of root.querySelectorAll(".chart")) {
      const c = this._charts[el.dataset.chart];
      const cross = el.querySelector(".cross"), tip = el.querySelector(".tip");
      if (!c || !host) { cross.style.visibility = "hidden"; tip.hidden = true; continue; }
      const box = host.getBoundingClientRect();
      const scale = c.W / box.width;
      const sx = Math.max(c.m.l, Math.min(c.W - c.m.r, (event.clientX - box.left) * scale));
      const time = c.x0 + (sx - c.m.l) / (c.W - c.m.l - c.m.r) * (c.x1 - c.x0);
      cross.setAttribute("x1", sx); cross.setAttribute("x2", sx); cross.style.visibility = "visible";
      if (el !== host) { tip.hidden = true; continue; }
      let rows = "";
      for (const ser of c.cfg.series) {
        let best = null;
        for (const p of ser.points) {
          if (p[1] == null) continue;
          const dist = ser.step ? (p[0] <= time ? time - p[0] : Infinity) : Math.abs(p[0] - time);
          if (!best || dist < best[0]) best = [dist, p[1]];
        }
        if (best && best[0] <= 20 * 60e3) rows += `<div><span><i class="key${ser.dash ? " dash" : ""}" style="border-color:${ser.color}"></i>${ser.name}</span><span>${this._num(best[1], c.cfg.tipDigits)} ${c.cfg.unit}</span></div>`;
      }
      tip.innerHTML = `<b>${this._day(time)} ${this._clock(Math.round(time / 300e3) * 300e3)}</b>${rows}`;
      tip.hidden = false;
      const left = sx / scale;
      tip.style.left = left > box.width * 0.62 ? "auto" : `${left + 14}px`;
      tip.style.right = left > box.width * 0.62 ? `${box.width - left + 14}px` : "auto";
    }
  }
}

if (!customElements.get("eos-cockpit-panel")) customElements.define("eos-cockpit-panel", EosCockpitPanel);
