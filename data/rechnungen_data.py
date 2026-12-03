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

