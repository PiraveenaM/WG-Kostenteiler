from data import rechnungen_data
from data.personen_data import (
    wg_bewohner_liste,
    personen_speichern,
    WG_BEWOHNER_ID,
    WG_BEWOHNER_NAME,
    WG_BEWOHNER_VORNAME,
    WG_BEWOHNER_EMAIL,
    WG_BEWOHNER_TELEFON
)


def person_existiert(vorname, name):
    """
    US1: WG-Bewohner:innen erfassen (Piraveena Murugupillai)
    
    Prüft, ob eine Person mit dem angegebenen Vor- und Nachnamen bereits in der Liste vorhanden ist.

    Rückgabewert:
        True  -> Person existiert bereits
        False -> Person wurde nicht gefunden
    """

    for person in wg_bewohner_liste:

        gleicher_vorname = (
            person[WG_BEWOHNER_VORNAME].lower()
            == vorname.lower()
        )

        gleicher_name = (
            person[WG_BEWOHNER_NAME].lower()
            == name.lower()
        )

        if gleicher_vorname and gleicher_name:
            return True

    return False


def naechste_id():
    """
    US1: WG-Bewohner:innen erfassen (Piraveena Murugupillai)
    
    Ermittelt die nächste freie ID für einen neu anzulegenden WG-Bewohner.

    Rückgabewert:
        Nächste freie Ganzzahl-ID
    """

    if len(wg_bewohner_liste) == 0:
        return 1

    groesste_id = 0

    for person in wg_bewohner_liste:

        if person[WG_BEWOHNER_ID] > groesste_id:
            groesste_id = person[WG_BEWOHNER_ID]

    return groesste_id + 1


def wg_bewohner():
    """
    US1: WG-Bewohner:innen erfassen (Piraveena Murugupillai)
    
    Erfasst die Stammdaten eines neuen WG-Bewohners über Benutzereingaben.

    Rückgabewert:
        Dictionary mit Name, Vorname, E-Mail-Adresse und Telefonnummer
    """

    name = input("Name: ").strip().title()

    vorname = input("Vorname: ").strip().title()

    email = input("E-Mail: ").strip().lower()

    telefon = input("Telefon: ").strip()

    return {
        WG_BEWOHNER_NAME: name,
        WG_BEWOHNER_VORNAME: vorname,
        WG_BEWOHNER_EMAIL: email,
        WG_BEWOHNER_TELEFON: telefon
    }


def personen_anlegen():
    """
    US1: WG-Bewohner:innen erfassen (Piraveena Murugupillai)

    Ermöglicht die Erfassung mehrerer neuer WG-Bewohner:innen.

    Vor dem Speichern werden Pflichtfelder geprüft, Dubletten erkannt und eine eindeutige ID vergeben.

    Die Liste wird nach jeder erfolgreichen Erfassung gespeichert.
    """

    while True:

        answer = input("\nNeuen Bewohner erfassen? (ja/nein): "
        ).strip().lower()

        if answer != "ja":

            print("WG-Bewohner Liste komplett")

            return

        neuer_wg_bewohner = wg_bewohner()

        if (neuer_wg_bewohner[WG_BEWOHNER_NAME] == ""):

            print("Fehler: Name darf nicht leer sein.")

            continue

        if (neuer_wg_bewohner[WG_BEWOHNER_VORNAME] == ""):

            print("Fehler: Vorname darf nicht leer sein.")

            continue

        if person_existiert(
            neuer_wg_bewohner[WG_BEWOHNER_VORNAME],
            neuer_wg_bewohner[WG_BEWOHNER_NAME]):

            print("Fehler: Diese Person existiert bereits.")

            continue

        neuer_wg_bewohner[WG_BEWOHNER_ID] = naechste_id()

        wg_bewohner_liste.append(neuer_wg_bewohner)

        if personen_speichern():

            print("WG-Bewohner wurde gespeichert.")

        else:

            wg_bewohner_liste.remove(neuer_wg_bewohner)

# US2: WG-Bewohner:innen anzeigen, löschen und bearbeiten (Enes Varol)

def wg_bewohner_anzeigen():
    """Kriterium 1: Zeigt alle WG-Bewohner:innen mit ID, Vorname und Name an.
    Ist die Liste leer, kommt nur ein Hinweis."""
    if len(wg_bewohner_liste) == 0:
        print("Es sind noch keine WG-Bewohner:innen erfasst.")
        return

    print("WG-Bewohner:innen:")
    for bewohner in wg_bewohner_liste:
        print(bewohner[WG_BEWOHNER_ID], bewohner[WG_BEWOHNER_VORNAME], bewohner[WG_BEWOHNER_NAME])


def person_finden(vorname, name):
    """Sucht eine Person über Vorname und Name.
    Geht alle Personen durch und vergleicht beide Namen. Dank strip() und lower()
    spielen Leerzeichen und Gross-/Kleinschreibung keine Rolle.
    Gibt die Person (Dictionary) zurück oder None, wenn es sie nicht gibt.
    Wird von personen_löschen() und personen_bearbeiten() verwendet."""
    for bewohner in wg_bewohner_liste:
        gleicher_vorname = bewohner[WG_BEWOHNER_VORNAME].lower() == vorname.strip().lower()
        gleicher_name = bewohner[WG_BEWOHNER_NAME].lower() == name.strip().lower()
        if gleicher_vorname and gleicher_name:
            return bewohner
    return None


def hat_offene_anteile(bewohner):
    """Kriterium 3: Prüft, ob eine Person noch offene Anteile hat.
    Geht alle Rechnungen durch: Ist die Person bei einer Rechnung dabei und ist
    ihr Bezahlstatus noch "offen", wird True zurückgegeben, sonst False.
    So kann niemand gelöscht werden, der noch etwas bezahlen muss."""
    ganzer_name = f"{bewohner[WG_BEWOHNER_VORNAME]} {bewohner[WG_BEWOHNER_NAME]}"
    for rechnung in rechnungen_data.rechnungen_liste:
        if ganzer_name in rechnung["personen"] and rechnung["bezahlstatus"][ganzer_name] == "offen":
            return True
    return False


def personen_löschen(vorname, name):
    """Kriterien 2–4: Löscht eine Person über Vorname und Name.
    Vorher zwei Kontrollen: Gibt es die Person? Hat sie noch offene Anteile?
    Nur wenn beides passt, wird sie aus der Liste entfernt und die Datei gespeichert.
    Gibt True zurück, wenn gelöscht wurde, sonst False."""
    bewohner = person_finden(vorname, name)

    if bewohner == None:
        print(f"{vorname} {name} wurde nicht gefunden.")
        return False

    if hat_offene_anteile(bewohner):
        print(f"{bewohner[WG_BEWOHNER_VORNAME]} {bewohner[WG_BEWOHNER_NAME]} hat noch offene Anteile "
              "und kann nicht gelöscht werden.")
        return False

    wg_bewohner_liste.remove(bewohner)
    personen_speichern()                       # Löschung in die Datei schreiben
    print(f"{bewohner[WG_BEWOHNER_VORNAME]} {bewohner[WG_BEWOHNER_NAME]} wurde gelöscht.")
    return True


def name_in_rechnungen_ersetzen(alter_name, neuer_name):
    """Ersetzt einen alten Namen in allen Rechnungen durch den neuen Namen.
    Nötig, weil in den Rechnungen der ganze Name ("Vorname Name") gespeichert ist.
    Angepasst werden: Personenliste, Bezahlstatus, Anteile, bezahlte Beträge
    und bezahlt_von."""
    for rechnung in rechnungen_data.rechnungen_liste:

        # Bereits bezahlte Beträge (aus US8) – gilt auch für entfernte Personen mit Guthaben
        if alter_name in rechnung["bezahlt_betraege"]:
            rechnung["bezahlt_betraege"][neuer_name] = rechnung["bezahlt_betraege"][alter_name]
            del rechnung["bezahlt_betraege"][alter_name]

        if alter_name in rechnung["personen"]:
            # Personenliste neu aufbauen, alter Name wird durch neuen ersetzt
            neue_liste = []
            for person in rechnung["personen"]:
                if person == alter_name:
                    neue_liste.append(neuer_name)
                else:
                    neue_liste.append(person)
            rechnung["personen"] = neue_liste

            # Bezahlstatus: Wert unter neuem Namen speichern, alten Eintrag löschen
            rechnung["bezahlstatus"][neuer_name] = rechnung["bezahlstatus"][alter_name]
            del rechnung["bezahlstatus"][alter_name]

            # Anteile (aus US7): gleich wie beim Bezahlstatus
            rechnung["anteile"][neuer_name] = rechnung["anteile"][alter_name]
            del rechnung["anteile"][alter_name]

        # Zahler (aus US7) ebenfalls umbenennen
        if rechnung["bezahlt_von"] == alter_name:
            rechnung["bezahlt_von"] = neuer_name


def personen_bearbeiten(vorname, name):
    """Ändert Vorname, Name, E-Mail und Telefon einer Person.
    Bei Enter bleibt der alte Wert. Der neue Name darf nicht schon bei einer
    anderen Person vorkommen. Ändert sich der Name, wird er auch in allen
    Rechnungen ersetzt. Gibt True zurück, wenn gespeichert wurde, sonst False."""
    bewohner = person_finden(vorname, name)

    if bewohner == None:
        print(f"{vorname} {name} wurde nicht gefunden.")
        return False

    print("Neue Angaben eingeben (Enter = unverändert lassen):")
    neuer_vorname = input(f"Vorname ({bewohner[WG_BEWOHNER_VORNAME]}): ").strip().title()
    neuer_name = input(f"Name ({bewohner[WG_BEWOHNER_NAME]}): ").strip().title()
    neue_email = input(f"E-Mail ({bewohner[WG_BEWOHNER_EMAIL]}): ").strip().lower()
    neues_telefon = input(f"Telefon ({bewohner[WG_BEWOHNER_TELEFON]}): ").strip()

    # Leere Eingabe = alter Wert bleibt
    if neuer_vorname == "":
        neuer_vorname = bewohner[WG_BEWOHNER_VORNAME]
    if neuer_name == "":
        neuer_name = bewohner[WG_BEWOHNER_NAME]
    if neue_email == "":
        neue_email = bewohner[WG_BEWOHNER_EMAIL]
    if neues_telefon == "":
        neues_telefon = bewohner[WG_BEWOHNER_TELEFON]

    # Gibt es den neuen Namen schon bei einer ANDEREN Person?
    andere_person = person_finden(neuer_vorname, neuer_name)
    if andere_person != None and andere_person != bewohner:
        print(f"Fehler: {neuer_vorname} {neuer_name} gibt es bereits.")
        return False

    # Namen auch in allen Rechnungen anpassen
    alter_ganzer_name = f"{bewohner[WG_BEWOHNER_VORNAME]} {bewohner[WG_BEWOHNER_NAME]}"
    neuer_ganzer_name = f"{neuer_vorname} {neuer_name}"
    if neuer_ganzer_name != alter_ganzer_name:
        name_in_rechnungen_ersetzen(alter_ganzer_name, neuer_ganzer_name)
        rechnungen_data.rechnungen_speichern()     # geänderte Rechnungen in die Datei schreiben

    # Neue Werte in der Person speichern
    bewohner[WG_BEWOHNER_VORNAME] = neuer_vorname
    bewohner[WG_BEWOHNER_NAME] = neuer_name
    bewohner[WG_BEWOHNER_EMAIL] = neue_email
    bewohner[WG_BEWOHNER_TELEFON] = neues_telefon
    personen_speichern()                       # Änderung in die Datei schreiben

    print(f"{neuer_ganzer_name} wurde gespeichert.")
    return True
