"""US3: Kategorien anlegen - Datenschicht (Kristina Stevic).

Hier liegen die Kategorien-Liste und das Lesen und Schreiben der Datei
kategorien.txt. Die Programmlogik (prüfen, anlegen, löschen) steht in
logic/kategorien_logic.py.

Die Kategorien stehen in einer Textdatei (eine pro Zeile), weil eine
Liste beim Beenden des Programms verloren geht. Der Pfad wird vom
Ordner dieses Moduls aus gebildet, damit die Datei immer in data/
landet, egal von wo aus das Programm gestartet wird.
"""

import os

DATEI = os.path.join(os.path.dirname(__file__), "kategorien.txt")

kategorien_liste = []


def kategorien_laden():
    """Liest alle Kategorien aus der Datei in die Liste."""
    # clear() statt einer neuen Liste, weil andere Module mit
    # "from data.kategorien_data import kategorien_liste" genau diese
    # Liste verwenden. Eine neue Liste würden sie nicht sehen.
    kategorien_liste.clear()
    try:
        with open(DATEI, "r", encoding="utf-8") as datei:
            for zeile in datei:
                name = zeile.strip()
                if name != "":
                    kategorien_liste.append(name)
    except FileNotFoundError:
        # Beim ersten Start oder wenn jemand die Datei gelöscht hat,
        # gibt es keine Datei. Die Liste bleibt dann einfach leer.
        pass
    except PermissionError:
        print("Fehler: Keine Berechtigung, die Kategorien zu lesen.")
    except OSError:
        print("Fehler: Die Kategorien konnten nicht geladen werden.")


def kategorien_speichern():
    """Schreibt die ganze Liste in die Datei.

    Gibt True zurück, wenn das Speichern geklappt hat, sonst False.
    """
    try:
        with open(DATEI, "w", encoding="utf-8") as datei:
            for name in kategorien_liste:
                datei.write(name + "\n")
    except PermissionError:
        print("Fehler: Keine Berechtigung, die Kategorien zu speichern.")
        return False
    except OSError:
        print("Fehler: Die Kategorien konnten nicht gespeichert werden.")
        return False
    else:
        return True
