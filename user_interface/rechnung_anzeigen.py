# US10: Alle Rechnungen anzeigen & filtern (Enes Varol)
# Zeigt die Rechnungen aus data/rechnungen_data.py im Terminal an
# und kann sie nach Monat, Person oder Bezahlstatus filtern.

from data import rechnungen_data
from logic import rechnung_logic


def rechnung_ausgeben(rechnung):
    """Gibt eine einzelne Rechnung aus: Nr., Betrag, Kategorie, Monat
    und bei jeder Person den Bezahlstatus."""
    print("------------------------------")
    print(f"Rechnungs-Nr.: {rechnung['nr']}")
    print(f"Betrag:        {rechnung['betrag']:.2f} CHF")
    print(f"Kategorie:     {rechnung['kategorie']}")
    print(f"Monat:         {rechnung['monat']}")
    print("Personen und Bezahlstatus:")
    for person in rechnung["personen"]:
        print(f"  - {person}: {rechnung['bezahlstatus'][person]}")


def rechnungen_anzeigen(liste):
    """Gibt alle Rechnungen einer Liste aus und am Schluss die Anzahl.
    Ist die Liste leer, kommt nur ein Hinweis. Wird von allen Anzeige- und
    Filterfunktionen verwendet, damit die Ausgabe überall gleich aussieht."""
    if len(liste) == 0:
        print("Es sind keine Rechnungen vorhanden.")
        return

    for rechnung in liste:
        rechnung_ausgeben(rechnung)
    print("------------------------------")
    print(f"Anzahl Rechnungen: {len(liste)}")


def alle_rechnungen_anzeigen():
    """Kriterium 1 + 4: Zeigt alle erfassten Rechnungen an."""
    print("\n=== Alle Rechnungen ===")
    rechnungen_anzeigen(rechnungen_data.rechnungen_liste)


def nach_monat_filtern():
    """Kriterium 2 + 3: Zeigt nur die Rechnungen eines Monats an.
    Der Monat wird zuerst geprüft (gleiche Prüfung wie beim Erfassen in US6).
    Passende Rechnungen kommen in eine neue Liste, die dann angezeigt wird."""
    monat = input("Monat (JJJJ-MM): ").strip()

    if not rechnung_logic.monat_gueltig(monat):
        print("Fehler: Ungültiges Format. Bitte den Monat als JJJJ-MM eingeben, z. B. 2026-11.")
        return

    gefiltert = []
    for rechnung in rechnungen_data.rechnungen_liste:
        if rechnung["monat"] == monat:
            gefiltert.append(rechnung)

    print(f"\n=== Rechnungen im Monat {monat} ===")
    rechnungen_anzeigen(gefiltert)


def nach_person_filtern():
    """Kriterium 2 + 3: Zeigt nur die Rechnungen an, bei denen eine Person betroffen ist.
    Gross-/Kleinschreibung beim Namen spielt keine Rolle."""
    name = input("Vorname und Name (z. B. Enes Varol): ").strip()

    if name == "":
        print("Fehler: Bitte einen Namen eingeben.")
        return

    gefiltert = []
    for rechnung in rechnungen_data.rechnungen_liste:
        for person in rechnung["personen"]:
            if person.lower() == name.lower():
                gefiltert.append(rechnung)

    print(f"\n=== Rechnungen von {name} ===")
    rechnungen_anzeigen(gefiltert)


def nach_status_filtern():
    """Kriterium 2 + 3: Zeigt die Rechnungen an, bei denen mindestens eine Person
    den gewählten Status hat ("offen" oder "bezahlt").
    break sorgt dafür, dass eine Rechnung nur einmal in der Liste landet."""
    status = input("Status (offen oder bezahlt): ").strip().lower()

    if status != "offen" and status != "bezahlt":
        print("Fehler: Ungültiger Status. Bitte 'offen' oder 'bezahlt' eingeben.")
        return

    gefiltert = []
    for rechnung in rechnungen_data.rechnungen_liste:
        for person in rechnung["personen"]:
            if rechnung["bezahlstatus"][person] == status:
                gefiltert.append(rechnung)
                break

    print(f"\n=== Rechnungen mit Status '{status}' ===")
    rechnungen_anzeigen(gefiltert)