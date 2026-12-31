# EOS Cockpit

Home-Assistant-Integration für [Akkudoktor EOS](https://github.com/Akkudoktor-EOS/EOS).
Sie liest den Plan von EOS, meldet den Ladestand des Speichers und setzt den Plan über ein
austauschbares Hardware-Modul um.

Stand: 0.1.0, erste Stufe. Die Konfiguration von EOS selbst (PV, Preise, Last) schreibt die
Integration noch nicht.

## Einrichtung

1. Repository im Marketplace (HACS) als benutzerdefiniertes Repository vom Typ „Integration" hinzufügen, installieren, Home Assistant neu starten.
2. Einstellungen > Geräte & Dienste > Integration hinzufügen > „EOS Cockpit".
3. Speicher und Ladestand-Sensor auswählen, Modul wählen.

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

## Diagramme

Der Sensor „Planverlauf" trägt im Attribut `series` je Intervall PV, Last, Preis, Netzbezug,
Einspeisung, geplanten Ladestand und Modus.

## Tests

    python tests/test_plan.py http://<eos>:8503
