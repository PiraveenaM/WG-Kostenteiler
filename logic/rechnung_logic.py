"""US7: Gerechte Aufteilung mit Rappen-Rest (Kristina Stevic).

Gerechnet wird in ganzen Rappen statt in Franken, weil Kommazahlen im
Computer ungenau sind und beim Runden sonst Rappen verloren gehen.
Beispiel: 100.00 CHF auf 3 Personen -> 33.34 / 33.33 / 33.33
Die Anteile stehen in der Rechnung unter "anteile" (Name -> CHF), die
zahlende Person unter "bezahlt_von".

US8: Unter "bezahlt_betraege" wird gespeichert, wie viel
jede Person schon bezahlt hat (Name -> CHF). Daraus ergibt sich:
    offener Betrag = Anteil - bereits bezahlt
    > 0 -> offen,   < 0 -> Guthaben,   = 0 -> ausgeglichen
"""

from data import rechnungen_data
from data import kategorien_data
from data import personen_data
from data.personen_data import (
    wg_bewohner_liste,
    WG_BEWOHNER_NAME,
    WG_BEWOHNER_VORNAME
)


def betrag_aufteilen(betrag, betroffene_personen):
    """Teilt den Betrag gerecht auf die betroffenen Personen auf.

    Erfüllt die Kriterien 1-3. Gibt ein Dictionary zurück, z. B.
    {"Anna Meier": 33.34, "Ben Huber": 33.33}.
    """
    anteile = {}
    anzahl = len(betroffene_personen)
    if anzahl == 0:
        return anteile

    # round() ist nötig, weil z. B. 0.29 * 100 im Computer
    # 28.999999999999996 ergibt und nicht genau 29.
    rappen_total = round(betrag * 100)
    grundanteil = rappen_total // anzahl
    rest = rappen_total % anzahl

    # Die Rappen, die beim Teilen übrig bleiben, gehen einzeln an die
    # ersten Personen. So ergibt die Summe immer genau den Betrag.
    nummer = 0
    for person in betroffene_personen:
        rappen = grundanteil
        if nummer < rest:
            rappen = rappen + 1
        anteile[person] = rappen / 100
        nummer = nummer + 1

    return anteile


def zahler_waehlen():
    """Lässt wählen, wer die Rechnung bezahlt hat (Kriterium 5).

    Gibt den Namen zurück oder None, wenn es keine Personen gibt.
    """
    if len(wg_bewohner_liste) == 0:
        print("Es gibt noch keine WG-Bewohner:innen. "
              "Bitte zuerst Personen anlegen.")
        return None

    print("Wer hat die Rechnung bezahlt?")
    nummer = 1
    for bewohner in wg_bewohner_liste:
        vorname = bewohner[WG_BEWOHNER_VORNAME]
        name = bewohner[WG_BEWOHNER_NAME]
        print(f"  {nummer}. {vorname} {name}")
        nummer = nummer + 1

    # Auswahl per Nummer statt per Name, damit nur Personen gewählt
    # werden können, die es im System gibt, und Tippfehler wegfallen.
    anzahl = len(wg_bewohner_liste)
    while True:
        auswahl = input("Nummer der Person: ").strip()
        gueltig = (nur_ziffern(auswahl)
                   and 1 <= int(auswahl) <= anzahl)

        if gueltig:
            bewohner = wg_bewohner_liste[int(auswahl) - 1]
            vorname = bewohner[WG_BEWOHNER_VORNAME]
            name = bewohner[WG_BEWOHNER_NAME]
            return f"{vorname} {name}"
        else:
            print(f"Fehler: Bitte eine Zahl von 1 bis {anzahl} eingeben.")


def offener_betrag(rechnung, person):
    """US8: Anteil minus bereits bezahlter Betrag einer Person.
    Positiv = offen, negativ = Guthaben, 0 = ausgeglichen.
    Funktioniert auch für Personen, die gar keinen Anteil (mehr) haben."""
    anteil = rechnung["anteile"].get(person, 0)
    bezahlt = rechnung["bezahlt_betraege"].get(person, 0)
    return round(anteil - bezahlt, 2)


def alle_namen(rechnung):
    """US8: Alle Personen mit Anteil ODER mit bereits bezahltem Betrag.
    Wer aus einer Rechnung entfernt wurde, aber schon bezahlt hat, ist hier auch dabei."""
    namen = list(rechnung["anteile"])
    for person in rechnung["bezahlt_betraege"]:
        if person not in namen:
            namen.append(person)
    return namen


def status_aktualisieren(rechnung):
    """US8: Setzt den Bezahlstatus aller betroffenen Personen neu:
    "offen", wenn noch etwas zu zahlen ist, sonst "bezahlt".
    Einträge mit 0 CHF bei bezahlt_betraege werden entfernt."""
    rechnung["bezahlstatus"] = {}
    for person in rechnung["personen"]:
        if offener_betrag(rechnung, person) > 0:
            rechnung["bezahlstatus"][person] = "offen"
        else:
            rechnung["bezahlstatus"][person] = "bezahlt"

    for person in list(rechnung["bezahlt_betraege"]):
        if rechnung["bezahlt_betraege"][person] == 0:
            del rechnung["bezahlt_betraege"][person]


def aufteilung_anzeigen(rechnung):
    """Zeigt die Aufteilung pro Person an (Kriterium 4).

    US8: zusätzlich, ob der Anteil offen, bezahlt oder ein
    Guthaben ist.
    """
    print(f"\n--- Aufteilung Rechnung {rechnung['nr']} ---")
    print(f"Bezahlt von: {rechnung['bezahlt_von']}")
    for person in alle_namen(rechnung):
        anteil = rechnung["anteile"].get(person, 0)
        offen = offener_betrag(rechnung, person)
        if offen > 0:
            info = f"offen {offen:.2f} CHF"
        elif offen < 0:
            info = f"Guthaben {-offen:.2f} CHF"
        else:
            info = "bezahlt"
        print(f"  {person:<25}{anteil:>10.2f} CHF   ({info})")

    total = 0
    for anteil in rechnung["anteile"].values():
        total = total + anteil
    print(f"  {'Total':<25}{total:>10.2f} CHF")


def rechnung_aufteilen(rechnung):
    """Berechnet die Anteile, speichert sie und zeigt sie an.

    Wird beim Erfassen (US6) und nach dem Bearbeiten (US8) aufgerufen.
    """
    rechnung["anteile"] = betrag_aufteilen(rechnung["betrag"],
                                           rechnung["personen"])

    # Wer die Rechnung bezahlt hat, schuldet sich den eigenen Anteil
    # nicht. Darum gilt dieser Anteil immer als bereits bezahlt.
    zahler = rechnung["bezahlt_von"]
    rechnung["bezahlt_betraege"][zahler] = rechnung["anteile"].get(zahler, 0)

    status_aktualisieren(rechnung)
    aufteilung_anzeigen(rechnung)


def bezahlstatus_bearbeiten():
    """
    US9: Bezahlstatus bearbeiten (Piraveena Murugupillai)
    
    Ermöglicht das Ändern des Bezahlstatus einer beteiligten Person 
    für eine bestehende Rechnung.

    Die Funktion prüft:
        - ob Rechnungen vorhanden sind
        - ob die Rechnungsnummer existiert
        - ob die Person an der Rechnung beteiligt ist
        - ob ein gültiger Status eingegeben wurde

    Der Status kann zwischen den Werten "offen" und "bezahlt" gewechselt werden.

    Nach einer erfolgreichen Änderung werden die Rechnungsdaten dauerhaft gespeichert. 
    """

    if len(rechnungen_data.rechnungen_liste) == 0:
        print("Es sind keine Rechnungen vorhanden.")
        return

    nr = input("Rechnungsnummer: ").strip()

    gefundene_rechnung = rechnung_finden(nr)

    if gefundene_rechnung is None:
        print("Fehler: Rechnungsnummer nicht gefunden.")
        return

    print("\nBeteiligte Personen:")

    for person in gefundene_rechnung["personen"]:
        status = gefundene_rechnung["bezahlstatus"][person]
        print(f"- {person} ({status})")

    person_eingabe = " ".join(
        input("\nPerson: ").strip().lower().split()
    )

    person = None

    for p in gefundene_rechnung["personen"]:
        if " ".join(p.lower().split()) == person_eingabe:
            person = p
            break

    if person is None:
        print("Fehler: Person nicht an dieser Rechnung beteiligt.")
        return

    try:

        aktueller_status = (
            gefundene_rechnung["bezahlstatus"][person]
        )

    except KeyError:

        print(
            "Fehler: Für diese Person existiert kein Bezahlstatus."
        )
        return

    print(f"Aktueller Status: {aktueller_status}")

    neuer_status = input(
        "Neuer Status (offen/bezahlt): "
    ).strip().lower()

    if neuer_status not in ["offen", "bezahlt"]:
        print("Fehler: Status muss 'offen' oder 'bezahlt' sein.")
        return

    if (
        person == gefundene_rechnung["bezahlt_von"]
        and neuer_status == "offen"
    ):
        print(
            "Fehler: Der Zahler kann nicht auf 'offen' gesetzt werden."
        )
        return

    gefundene_rechnung["bezahlstatus"][person] = neuer_status

    # US8: Bezahlten Betrag passend zum Status setzen
    if neuer_status == "bezahlt":
        gefundene_rechnung["bezahlt_betraege"][person] = gefundene_rechnung["anteile"][person]
    elif person in gefundene_rechnung["bezahlt_betraege"]:
        del gefundene_rechnung["bezahlt_betraege"][person]

    # NEU: Änderung in die Datei schreiben, damit sie nach einem Neustart noch da ist
    rechnungen_data.rechnungen_speichern()

    # Erfolgsmeldung ausgeben
    print(
        f"Status von {person} wurde auf '{neuer_status}' geändert."
    )


# US6: Rechnung erfassen (Enes Varol)
# Prüft alle Eingaben und legt eine neue Rechnung an.

def rechnung_existiert(nr):
    """Prüft, ob es eine Rechnungs-Nr. schon gibt (True/False).
    Gross-/Kleinschreibung spielt keine Rolle, damit R001 und r001 nicht doppelt vorkommen."""
    for rechnung in rechnungen_data.rechnungen_liste:
        if rechnung["nr"].lower() == nr.lower():
            return True
    return False


def rechnungsnummer_einlesen(eigene_nr=""):
<<<<<<< HEAD
    """Fragt die Rechnungs-Nr. ab, bis sie gültig ist, und gibt sie zurück.
    US8: eigene_nr ist beim Bearbeiten die bisherige Nr. der Rechnung.
=======
    """Fragt die Rechnungs-Nr. so lange ab, bis sie nicht leer und noch nicht vergeben ist.
    NEU (US8): eigene_nr ist beim Bearbeiten die bisherige Nr. der Rechnung.
>>>>>>> db1cf6d98756e04e81b7a537aaa2df90343c9f8d
    Diese darf wieder eingegeben werden, ohne dass "gibt es bereits" erscheint."""
    while True:
        nr = input("Rechnungs-Nr.: ").strip()

        if nr == "":
            print("Fehler: Die Rechnungs-Nr. darf nicht leer sein.")
        elif rechnung_existiert(nr) and nr.lower() != eigene_nr.lower():
            print(f"Fehler: Die Rechnungs-Nr. '{nr}' gibt es bereits.")
        else:
            return nr


def nur_ziffern(text):
    """Prüft, ob ein Text nur aus Ziffern 0–9 besteht und nicht leer ist.
    Wird vor int() verwendet, damit das Programm bei Buchstaben nicht abstürzt."""
    if text == "":
        return False
    for zeichen in text:
        if zeichen not in "0123456789":
            return False
    return True


def monat_gueltig(text):
    """Prüft, ob ein Text ein gültiger Monat im Format JJJJ-MM ist, z. B. 2026-11.
    Kontrolliert Länge, Bindestrich, Ziffern und ob der Monat zwischen 1 und 12 liegt.
    Wird auch beim Filtern nach Monat (US10) verwendet."""
    if len(text) != 7 or text[4] != "-":
        return False

    jahr = text[0:4]
    monat = text[5:7]
    if not nur_ziffern(jahr) or not nur_ziffern(monat):
        return False

    return 1 <= int(monat) <= 12


def monat_einlesen():
    """Fragt den Monat so lange ab, bis er gültig ist (JJJJ-MM), und gibt ihn zurück."""
    while True:
        monat = input("Monat (JJJJ-MM): ").strip()

        if monat_gueltig(monat):
            return monat
        else:
            print("Fehler: Bitte den Monat im Format JJJJ-MM eingeben, z. B. 2026-11.")


def betrag_gueltig(text):
    """Prüft, ob ein Text ein gültiger Betrag ist, z. B. 120.50.
    Erlaubt sind nur Ziffern und ein Punkt mit höchstens 2 Stellen danach (Rappen).
    Der Betrag muss grösser als 0 sein."""
    if text == "":
        return False

    anzahl_punkte = 0
    stellen_nach_punkt = 0
    for zeichen in text:
        if zeichen == ".":
            anzahl_punkte = anzahl_punkte + 1
        elif zeichen in "0123456789":
            if anzahl_punkte == 1:
                stellen_nach_punkt = stellen_nach_punkt + 1
        else:
            return False          # Buchstabe, Komma, Minus usw.

    if anzahl_punkte > 1 or stellen_nach_punkt > 2:
        return False
    if text[0] == "." or text[-1] == ".":
        return False

    return float(text) > 0


def betrag_einlesen():
    """Fragt den Betrag so lange ab, bis er gültig ist, und gibt ihn als Zahl (float) zurück."""
    while True:
        betrag = input("Betrag in CHF: ").strip()

        if betrag_gueltig(betrag):
            return float(betrag)
        else:
            print("Fehler: Bitte eine positive Zahl eingeben, Rappen mit Punkt "
                  "und höchstens 2 Dezimalstellen, z. B. 120.50")


def kategorie_waehlen():
    """Zeigt alle Kategorien mit Nummer an und lässt eine auswählen.
    Mit der Nummer muss man den Namen nicht abtippen, so gibt es keine Tippfehler.
    Gibt den Namen der Kategorie zurück oder None, wenn es noch keine gibt."""
    if len(kategorien_data.kategorien_liste) == 0:
        print("Es gibt noch keine Kategorien. Bitte zuerst eine Kategorie anlegen.")
        return None

    print("Kategorien:")
    nummer = 1
    for kategorie in kategorien_data.kategorien_liste:
        print(f"  {nummer}. {kategorie}")
        nummer = nummer + 1

    while True:
        auswahl = input("Nummer der Kategorie: ").strip()

        if nur_ziffern(auswahl) and 1 <= int(auswahl) <= len(kategorien_data.kategorien_liste):
            return kategorien_data.kategorien_liste[int(auswahl) - 1]
        else:
            print(f"Fehler: Bitte eine Zahl von 1 bis {len(kategorien_data.kategorien_liste)} eingeben.")


def personen_waehlen():
    """Zeigt alle WG-Bewohner:innen mit Nummer an und lässt eine oder mehrere auswählen.
    Mit Enter ist die Auswahl fertig. Eine Person kann nicht doppelt gewählt werden.
    Gibt eine Liste mit den ganzen Namen zurück, z. B. ["Anna Meier", "Ben Huber"],
    oder None, wenn es noch keine Personen gibt."""
    if len(personen_data.wg_bewohner_liste) == 0:
        print("Es gibt noch keine WG-Bewohner:innen. Bitte zuerst Personen anlegen.")
        return None

    print("WG-Bewohner:innen:")
    nummer = 1
    for bewohner in personen_data.wg_bewohner_liste:
        print(f"  {nummer}. {bewohner[WG_BEWOHNER_VORNAME]} {bewohner[WG_BEWOHNER_NAME]}")
        nummer = nummer + 1

    gewaehlte_personen = []
    while True:
        auswahl = input("Nummer der Person (Enter = fertig): ").strip()

        if auswahl == "":
            if len(gewaehlte_personen) == 0:
                print("Fehler: Bitte mindestens eine Person wählen.")
            else:
                return gewaehlte_personen
        elif nur_ziffern(auswahl) and 1 <= int(auswahl) <= len(personen_data.wg_bewohner_liste):
            bewohner = personen_data.wg_bewohner_liste[int(auswahl) - 1]
            ganzer_name = f"{bewohner[WG_BEWOHNER_VORNAME]} {bewohner[WG_BEWOHNER_NAME]}"
            if ganzer_name in gewaehlte_personen:
                print(f"{ganzer_name} ist bereits gewählt.")
            else:
                gewaehlte_personen.append(ganzer_name)
                print(f"{ganzer_name} hinzugefügt.")
        else:
            print(f"Fehler: Bitte eine Zahl von 1 bis {len(personen_data.wg_bewohner_liste)} eingeben.")


def frist_gueltig(text):
    """Prüft, ob ein Text ein gültiges Datum im Format JJJJ-MM-TT ist, z. B. 2026-11-30.
    Kontrolliert Format, Monat, Anzahl Tage pro Monat und den 29. Februar
    (nur in einem Schaltjahr erlaubt)."""
    if len(text) != 10 or text[4] != "-" or text[7] != "-":
        return False

    jahr = text[0:4]
    monat = text[5:7]
    tag = text[8:10]
    if not nur_ziffern(jahr) or not nur_ziffern(monat) or not nur_ziffern(tag):
        return False

    if int(monat) < 1 or int(monat) > 12:
        return False

    # 29. Februar nur in einem Schaltjahr
    if int(monat) == 2 and int(tag) == 29:
        j = int(jahr)
        schaltjahr = (j % 4 == 0 and j % 100 != 0) or j % 400 == 0
        if not schaltjahr:
            return False

    # Maximale Anzahl Tage pro Monat (Februar mit 29, damit Schaltjahre gehen)
    tage_pro_monat = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    return 1 <= int(tag) <= tage_pro_monat[int(monat) - 1]


def frist_einlesen():
    """Fragt die Frist so lange ab, bis sie gültig ist (JJJJ-MM-TT), und gibt sie zurück."""
    while True:
        frist = input("Frist (JJJJ-MM-TT): ").strip()

        if frist_gueltig(frist):
            return frist
        else:
            print("Fehler: Bitte die Frist im Format JJJJ-MM-TT eingeben, z. B. 2026-11-30.")


def rechnung_erfassen():
    """Erfasst eine neue Rechnung.
    Fragt nacheinander Nr., Monat, Kategorie, Betrag, Personen, Zahler und Frist ab.
    Jede Eingabe wird geprüft, bevor es weitergeht. Danach wird die Rechnung in
    rechnungen_liste gespeichert, aufgeteilt (US7) und in die Datei geschrieben."""
    print("\n--- Neue Rechnung erfassen ---")

    nr = rechnungsnummer_einlesen()
    monat = monat_einlesen()

    kategorie = kategorie_waehlen()
    if kategorie == None:
        return

    betrag = betrag_einlesen()

    betroffene_personen = personen_waehlen()
    if betroffene_personen == None:
        return

    zahler = zahler_waehlen()          # US7: wer hat bezahlt?

    frist = frist_einlesen()

    neue_rechnung = {
        "nr": nr,
        "monat": monat,
        "kategorie": kategorie,
        "betrag": betrag,
        "personen": betroffene_personen,
        "bezahlstatus": {},          # wird in rechnung_aufteilen() gesetzt
        "frist": frist,
        "bezahlt_von": zahler,
        "bezahlt_betraege": {}}      # NEU (US8): noch niemand hat etwas bezahlt

    rechnungen_data.rechnungen_liste.append(neue_rechnung)

    print(f"\nRechnung {nr} wurde gespeichert:")
    print(f" Monat:     {monat}")
    print(f" Kategorie: {kategorie}")
    print(f" Betrag:    {betrag:.2f} CHF")
    print(f" Personen: {betroffene_personen}")
    print(f" Frist:    {frist}")

    rechnung_aufteilen(neue_rechnung)   # US7: Anteile berechnen und anzeigen
    rechnungen_data.rechnungen_speichern()                     # in die Datei schreiben



# US8: Rechnungsdetails bearbeiten (Julian Erni)
# Nr., Monat, Kategorie, Betrag und betroffene Personen können geändert werden.
# Es werden dieselben Einlese-Funktionen wie beim Erfassen verwendet,
# damit auch dieselben Eingabeprüfungen gelten.
# Am Schluss werden die Anteile neu berechnet und die Datei gespeichert.

def rechnung_finden(nr):
    """Gibt die Rechnung mit dieser Nr. zurück oder None."""
    for rechnung in rechnungen_data.rechnungen_liste:
        if rechnung["nr"].lower() == nr.strip().lower():
            return rechnung
    return None


def rechnung_bearbeiten():
    """Lässt die Angaben einer bestehenden Rechnung ändern."""
    if len(rechnungen_data.rechnungen_liste) == 0:
        print("Es sind keine Rechnungen vorhanden.")
        return

    nr = input("Rechnungs-Nr. der Rechnung, die du bearbeiten willst: ")
    rechnung = rechnung_finden(nr)
    if rechnung == None:
        print(f"Fehler: Die Rechnung '{nr.strip()}' gibt es nicht.")
        return

    while True:
        print(f"\n--- Rechnung {rechnung['nr']} bearbeiten ---")
        print(f"1. Rechnungs-Nr.:  {rechnung['nr']}")
        print(f"2. Monat:          {rechnung['monat']}")
        print(f"3. Kategorie:      {rechnung['kategorie']}")
        print(f"4. Betrag:         {rechnung['betrag']:.2f} CHF")
        print(f"5. Personen:       {', '.join(rechnung['personen'])}")
        print("6. Speichern und zurück")
        wahl = input("Was möchtest du ändern? ").strip()

        if wahl == "1":
            rechnung["nr"] = rechnungsnummer_einlesen(rechnung["nr"])
        elif wahl == "2":
            rechnung["monat"] = monat_einlesen()
        elif wahl == "3":
            kategorie = kategorie_waehlen()
            if kategorie != None:
                rechnung["kategorie"] = kategorie
        elif wahl == "4":
            rechnung["betrag"] = betrag_einlesen()
        elif wahl == "5":
            neue_personen = personen_waehlen()
            if neue_personen != None:
                rechnung["personen"] = neue_personen
        elif wahl == "6":
            break
        else:
            print("Bitte eine Zahl von 1 bis 6 eingeben.")

    # Anteile neu berechnen (US7) -> Bezahlstatus, Guthaben und Differenzen stimmen wieder
    rechnung_aufteilen(rechnung)
    rechnungen_data.rechnungen_speichern()
    print(f"\nRechnung {rechnung['nr']} wurde gespeichert.")