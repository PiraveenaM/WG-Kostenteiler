# US6: Rechnungsliste und Speichern/Laden in rechnungen.txt (Enes Varol)
# US8: Rechnungsdetails bearbeiten (Julian Erni)
# Hier werden alle Rechnungen der WG gespeichert.
# Jede Rechnung ist ein Dictionary mit:
# nr, monat (JJJJ-MM), kategorie, betrag, personen (Liste mit Namen),
# bezahlstatus (Dictionary: Name -> "offen" oder "bezahlt"), frist (JJJJ-MM-TT),
# bezahlt_von (wer bezahlt hat), anteile (Dictionary: Name -> Betrag, aus US7)
# und bezahlt_betraege (Dictionary: Name -> bereits bezahlter Betrag, für US8)

import os

from logic import rechnung_logic

rechnungen_liste = []


def rechnung_finden(nr):
    """NEU (US8): Gibt die Rechnung mit dieser Nr. zurück oder None."""
    for rechnung in rechnungen_liste:
        if rechnung["nr"].lower() == nr.strip().lower():
            return rechnung
    return None


# US8: Rechnungsdetails bearbeiten (Julian Erni)
# Nr., Monat, Kategorie, Betrag und betroffene Personen können geändert werden.
# Es werden dieselben Einlese-Funktionen wie beim Erfassen verwendet,
# damit auch dieselben Eingabeprüfungen gelten.
# Am Schluss werden die Anteile neu berechnet und die Datei gespeichert.

def rechnung_bearbeiten():
    """Lässt die Angaben einer bestehenden Rechnung ändern."""
    if len(rechnungen_liste) == 0:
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
            rechnung["nr"] = rechnung_logic.rechnungsnummer_einlesen(rechnung["nr"])
        elif wahl == "2":
            rechnung["monat"] = rechnung_logic.monat_einlesen()
        elif wahl == "3":
            kategorie = rechnung_logic.kategorie_waehlen()
            if kategorie != None:
                rechnung["kategorie"] = kategorie
        elif wahl == "4":
            rechnung["betrag"] = rechnung_logic.betrag_einlesen()
        elif wahl == "5":
            neue_personen = rechnung_logic.personen_waehlen()
            if neue_personen != None:
                rechnung["personen"] = neue_personen
        elif wahl == "6":
            break
        else:
            print("Bitte eine Zahl von 1 bis 6 eingeben.")

    # Anteile neu berechnen (US7) -> Bezahlstatus, Guthaben und Differenzen stimmen wieder
    rechnung_logic.rechnung_aufteilen(rechnung)
    rechnungen_speichern()
    print(f"\nRechnung {rechnung['nr']} wurde gespeichert.")


# Speichern und Laden der Rechnungen (Datei data/rechnungen.txt)
# Aufbau pro Rechnung, jede Angabe auf einer eigenen Zeile (wie in Notebook S08):
#   nr, monat, kategorie, betrag, frist, bezahlt_von, Anzahl Personen,
#   danach pro Person 3 Zeilen: Name, Bezahlstatus, Anteil,
#   NEU (US8): danach Anzahl Zahlungen und pro Zahlung 2 Zeilen: Name, bezahlter Betrag

DATEI = os.path.join(os.path.dirname(__file__), "rechnungen.txt")


def rechnungen_speichern():
    """Schreibt alle Rechnungen in die Datei (alter Inhalt wird überschrieben)."""
    with open(DATEI, "w", encoding="utf-8") as datei:
        for rechnung in rechnungen_liste:
            datei.write(rechnung["nr"] + "\n")
            datei.write(rechnung["monat"] + "\n")
            datei.write(rechnung["kategorie"] + "\n")
            datei.write(str(rechnung["betrag"]) + "\n")
            datei.write(rechnung["frist"] + "\n")
            datei.write(rechnung["bezahlt_von"] + "\n")
            datei.write(str(len(rechnung["personen"])) + "\n")
            for person in rechnung["personen"]:
                datei.write(person + "\n")
                datei.write(rechnung["bezahlstatus"][person] + "\n")
                datei.write(str(rechnung["anteile"][person]) + "\n")
            # NEU (US8): bereits bezahlte Beträge
            datei.write(str(len(rechnung["bezahlt_betraege"])) + "\n")
            for person in rechnung["bezahlt_betraege"]:
                datei.write(person + "\n")
                datei.write(str(rechnung["bezahlt_betraege"][person]) + "\n")


def rechnungen_laden():
    """Liest alle Rechnungen aus der Datei in die Liste."""
    rechnungen_liste.clear()
    try:
        with open(DATEI, "r", encoding="utf-8") as datei:
            nr = datei.readline()
            while nr != "":                     # leere Zeile = Ende der Datei
                monat = datei.readline().rstrip("\n")
                kategorie = datei.readline().rstrip("\n")
                betrag = float(datei.readline())
                frist = datei.readline().rstrip("\n")
                bezahlt_von = datei.readline().rstrip("\n")
                anzahl = int(datei.readline())

                # Personen, Bezahlstatus und Anteile wieder aufbauen
                betroffene_personen = []
                bezahlstatus = {}
                anteile = {}
                for i in range(anzahl):
                    person = datei.readline().rstrip("\n")
                    betroffene_personen.append(person)
                    bezahlstatus[person] = datei.readline().rstrip("\n")
                    anteile[person] = float(datei.readline())

                # NEU (US8): bereits bezahlte Beträge wieder aufbauen
                bezahlt_betraege = {}
                anzahl_zahlungen = int(datei.readline())
                for i in range(anzahl_zahlungen):
                    person = datei.readline().rstrip("\n")
                    bezahlt_betraege[person] = float(datei.readline())

                rechnung = {
                    "nr": nr.rstrip("\n"),
                    "monat": monat,
                    "kategorie": kategorie,
                    "betrag": betrag,
                    "personen": betroffene_personen,
                    "bezahlstatus": bezahlstatus,
                    "frist": frist,
                    "bezahlt_von": bezahlt_von,
                    "anteile": anteile,
                    "bezahlt_betraege": bezahlt_betraege}
                rechnungen_liste.append(rechnung)

                nr = datei.readline()           # Nr. der nächsten Rechnung
    except FileNotFoundError:
        return      # beim allerersten Start gibt es die Datei noch nicht
    except ValueError:
        print("Fehler: rechnungen.txt hat ein ungültiges Format. Rechnungen wurden nicht geladen.")
        rechnungen_liste.clear()

