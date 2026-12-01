import os

DATEI = os.path.join(
    os.path.dirname(__file__),
    "personen.txt"
)

wg_bewohner_liste = []

WG_BEWOHNER_ID = "id"
WG_BEWOHNER_NAME = "name"
WG_BEWOHNER_VORNAME = "vorname"
WG_BEWOHNER_EMAIL = "email"
WG_BEWOHNER_TELEFON = "telefon"


def personen_laden():
    """
    US1: WG-Bewohner:innen erfassen (Piraveena Murugupillai)

    Lädt alle gespeicherten WG-Bewohner:innen aus der Datei personen.txt und speichert 
    sie in der Liste wg_bewohner_liste.

    Falls die Datei noch nicht existiert, wird keine Fehlermeldung ausgegeben.
    """

    wg_bewohner_liste.clear()

    try:

        with open(
            DATEI,
            "r",
            encoding="utf-8"
        ) as datei:

            id_zeile = datei.readline()

            while id_zeile != "":

                person = {
                    WG_BEWOHNER_ID:
                        int(id_zeile.strip()),
                    WG_BEWOHNER_NAME:
                        datei.readline().strip(),
                    WG_BEWOHNER_VORNAME:
                        datei.readline().strip(),
                    WG_BEWOHNER_EMAIL:
                        datei.readline().strip(),
                    WG_BEWOHNER_TELEFON:
                        datei.readline().strip()
                }

                wg_bewohner_liste.append(person)

                id_zeile = datei.readline()

    except FileNotFoundError:
        pass

    except ValueError:
        print("Fehler: Ungültige Daten in personen.txt")

    except OSError:
        print(
            "Fehler: Personen konnten nicht geladen werden."
        )


def personen_speichern():
    """
    US1: WG-Bewohner:innen erfassen (Piraveena Murugupillai)

    Speichert alle vorhandenen WG-Bewohner:innen aus der Liste wg_bewohner_liste 
    dauerhaft in der Datei personen.txt.

    Rückgabewert:
        True  -> Speichern erfolgreich
        False -> Fehler beim Speichern
    """

    try:

        with open(
            DATEI,
            "w",
            encoding="utf-8"
        ) as datei:

            for person in wg_bewohner_liste:

                datei.write(
                    str(person[WG_BEWOHNER_ID]) + "\n"
                )

                datei.write(
                    person[WG_BEWOHNER_NAME] + "\n"
                )

                datei.write(
                    person[WG_BEWOHNER_VORNAME] + "\n"
                )

                datei.write(
                    person[WG_BEWOHNER_EMAIL] + "\n"
                )

                datei.write(
                    person[WG_BEWOHNER_TELEFON] + "\n"
                )

    except OSError:

        print(
            "Fehler: Personen konnten nicht gespeichert werden."
        )

        return False

    return True