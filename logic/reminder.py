from datetime import date
from logic import rechnung_logic
from data.rechnungen_data import (
    rechnungen_liste
)

def zeige_ueberfaellige_rechnungen():
    """
    US5: Reminder für überfällige Rechnungen (Piraveena Murugupillai)

    Durchsucht alle gespeicherten Rechnungen nach überfälligen Rechnungsanteilen.

    Als überfällig gelten nur Rechnungsanteile, deren Frist überschritten 
    wurde und deren Bezahlstatus auf "offen" steht.

    Für jede betroffene Person wird der aktuell offene Betrag ermittelt.

    Die gefundenen Einträge werden nach:
        - Frist
        - Rechnungsnummer
        - Person

    sortiert und anschliessend in der Konsole ausgegeben.

    Ungültige Datumsangaben oder fehlerhafte Rechnungsdaten werden 
    erkannt und mit einer Fehlermeldung ausgegeben.
    """

    heute = date.today()

    print(f"Heutiges Datum: {heute}")

    ueberfaellige_rechnungen = []

    for rechnung in rechnungen_liste:

        try:

            frist = date.fromisoformat(rechnung["frist"])

        except ValueError:

            nummer = rechnung.get("nr", "unbekannt")

            print(
                f"Fehler: Ungültiges Datum in Rechnung "
                f"{nummer}"
            )

            continue

        if frist < heute:

            try:

                for person, status in rechnung["bezahlstatus"].items():

                    if status == "offen":

                        offener_betrag = rechnung_logic.offener_betrag(
                            rechnung,
                            person
                        )

                        if offener_betrag > 0:

                            ueberfaellige_rechnungen.append({

                                "nr": rechnung["nr"],
                                "monat": rechnung["monat"],
                                "kategorie": rechnung["kategorie"],
                                "frist": rechnung["frist"],
                                "person": person,
                                "betrag": offener_betrag,
                                "bezahlt_von": rechnung["bezahlt_von"]

                            })

            except KeyError:

                nummer = rechnung.get("nr", "unbekannt")

                print(
                    f"Fehlerhafte Daten in Rechnung "
                    f"{nummer}"
                )

                continue

    if len(ueberfaellige_rechnungen) == 0:
        print("\nKeine überfälligen Rechnungen vorhanden.")

    else:
        print("\nÜberfällige Rechnungen:")

        ueberfaellige_rechnungen.sort(
             key=lambda r: (
                 r["frist"], 
                 r["nr"],
                 r["person"]
            )
        )

        for rechnung in ueberfaellige_rechnungen:
            print("------------------------------")
            print("Rechnungsnummer:", rechnung["nr"])
            print("Monat:", rechnung["monat"])
            print("Kategorie:", rechnung["kategorie"])
            print("Frist:", rechnung["frist"])
            print("Person:", rechnung["person"])
            print("Bezahlt von:", rechnung["bezahlt_von"])
            print(f"Offener Betrag: CHF {rechnung['betrag']:.2f}")