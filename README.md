# EOS Cockpit

Home-Assistant-Integration für [Akkudoktor EOS](https://github.com/Akkudoktor-EOS/EOS).
Sie liest den Plan von EOS, meldet den Ladestand des Speichers und setzt den Plan über ein
austauschbares Hardware-Modul um.

Stand: 0.3.0. Standort, PV-Flächen, Strompreis (Tibber oder fest), Einspeisung, Jahresverbrauch,
Wetterdienst und Speicher werden im Dialog abgefragt und nach EOS geschrieben. EOSdash wird dafür
nicht gebraucht. Der Tibber-Token wird an EOS übergeben und in Home Assistant nicht gespeichert.

## Einrichtung

1. Repository im Marketplace (HACS) als benutzerdefiniertes Repository vom Typ „Integration" hinzufügen, installieren, Home Assistant neu starten.
2. Einstellungen > Geräte & Dienste > Integration hinzufügen > „EOS Cockpit".
3. Den Dialog durchgehen. Vorhandene Werte aus EOS sind vorbelegt; geschrieben wird nur, was abweicht.
4. Später ändern: „Konfigurieren" öffnet ein Menü mit denselben Abschnitten.

Gesteuert wird erst, wenn der Schalter „Steuerung durch EOS" an ist. Der Schalter „Trockenlauf"
ist anfangs an: Befehle werden dann nur protokolliert (Sensor „Letzte Aktion").

## Betriebsarten

EOS kennt viele Modi, ein Modul muss nur vier verstehen:

| Modus | Bedeutung | aus EOS |
|---|---|---|
| `normal` | Eigenverbrauch | SELF_CONSUMPTION, PEAK_SHAVING |
| `charge` | Netzladen mit `power_w` | FORCED_CHARGE, GRID_SUPPORT_IMPORT |
| `hold` | nicht entladen | NON_EXPORT, IDLE |
| `export` | aus dem Speicher einspeisen mit `power_w` | GRID_SUPPORT_EXPORT |

Ohne brauchbaren Plan (EOS nicht erreichbar, Plan zu alt) gilt `normal`.

## Module

- **Eigene Skripte:** je Modus ein Skript. Variablen: `mode`, `power_w` (auch `power`), `factor`, `eos_mode`, `minutes` (auch `dauer`).
- **Victron GX (ESS):** setzt Entladegrenze, Ladestrom-Grenze und einen Ladeplan über HA-Entitäten.
- **Nur anzeigen.**

Ein neues Modul ist eine Datei in `custom_components/eos_cockpit/drivers/` mit einer Klasse, die
`Driver` erweitert (`schema` für das Formular, `apply` für den Befehl), plus ein Eintrag in `DRIVERS`.

## Panel

In der Seitenleiste erscheint „EOS Cockpit": aktuelle Betriebsart, Kennzahlen, Energiefluss, Strompreis,
Erzeugung und Verbrauch (gemessen und Prognose), Ladestand mit geplanter Betriebsart, Fahrplan und Tabelle.
Die Leistungssensoren für Energiefluss und Messkurven wählst du unter „Konfigurieren" > „Messwerte".

Vorschau ohne Home Assistant: `python tests/preview/make_mock.py http://<eos>:8503`, dann im Projektordner
`python -m http.server 8765` und `http://localhost:8765/tests/preview/index.html` öffnen (`?dark` für dunkel).

## Tests

    python tests/test_plan.py http://<eos>:8503
    python tests/test_eos_config.py http://<eos>:8503

Mit Adresse lesen die Tests nur von EOS.

## Prognosen

- **Last:** Standardprofil von EOS nach Jahresverbrauch oder aus dem gemessenen Verbrauch (Stundenmittel der letzten vier Wochen, zur Hälfte vom gleichen Wochentag). Die eigene Prognose wird stündlich an EOS übergeben (`LoadImport`).
- **PV:** Akkudoktor, Forecast.Solar oder Solcast. Solcast ruft EOS Cockpit selbst ab, alle 3 Stunden (8 Abrufe am Tag, der freie Zugang erlaubt 10), und übergibt die Reihe an EOS (`PVForecastImport`). Die letzte Antwort bleibt über Neustarts erhalten.

## Panel

Drei Tabs: Übersicht (Kacheln, Energiefluss, Zeitleiste, Fahrplan), Prognose (Diagramme, Stundentabelle), Einstellungen (Steuerung, Trockenlauf, Datenquellen).

## Einstellungen und Übersteuerung

Der Tab „Einstellungen" enthält alle Einstellungen mit Beschreibung: EOS-Server, Standort, PV-Flächen und Prognose, Strompreis, Verbrauch und Wetter, Speicher (mit Verschleißkosten), Wechselrichter und Netzanschluss, Planung (Horizont, Takt), Messwerte und Steuermodul. „Speichern und an EOS übertragen" schreibt nur, was von EOS abweicht. Der Dialog unter Geräte & Dienste bleibt als zweiter Weg erhalten.

Mit der Übersteuerung lässt sich eine Betriebsart (Normalbetrieb, Netzladen mit Leistung, Entladen sperren, Einspeisen) für 15 Minuten bis 12 Stunden erzwingen. Sie gilt auch bei ausgeschalteter Steuerung, übersteht einen Neustart und endet von selbst; im Trockenlauf wird nur protokolliert.

## Log

Der Tab „Log" zeigt, was an EOS ging (Ladestand, Prognosen, Konfiguration), was von EOS und Solcast kam (Pläne mit Wechseln und Kosten), was geschaltet wurde und was fehlschlug. Wiederholungen werden zusammengefasst, jede Zeile lässt sich für die Rohdaten aufklappen. Das Log hält 400 Einträge im Speicher und beginnt mit jedem Neustart von Home Assistant neu.
