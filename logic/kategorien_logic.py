"""Programmlogik für Kategorien.

US3: Kategorien anlegen (Kristina Stevic)
US4: Kategorien anzeigen, löschen und umbenennen (Julian Erni)

Die Liste und das Speichern liegen in data/kategorien_data.py.
"""

from data import rechnungen_data
from data.kategorien_data import (
    kategorien_liste,
    kategorien_laden,
    kategorien_speichern
)


def kategorie_existiert(name):
    """Sucht eine Kategorie, Gross-/Kleinschreibung egal.

    Gibt den gespeicherten Namen zurück oder False, wenn es die
    Kategorie nicht gibt.
    """
    for kategorie in kategorien_liste:
        if kategorie.lower() == name.lower():
            return kategorie
    return False


def kategorie_anlegen():
    """Fragt einen Namen ab, prüft ihn und speichert die Kategorie."""
    while True:
        name = input("Name der neuen Kategorie: ").strip()

        if name == "":
            print("Fehler: Ein leerer Name wird nicht übernommen.")
        elif kategorie_existiert(name):
            print(f"Fehler: Die Kategorie '{name}' gibt es bereits.")
        else:
            kategorien_liste.append(name)
            if kategorien_speichern():
                print(f"Kategorie '{name}' wurde gespeichert.")
            else:
                # Wieder entfernen, sonst wäre die Kategorie zwar in
                # der Liste, nach einem Neustart aber verschwunden.
                kategorien_liste.remove(name)
            return

        nochmal = input("Nochmals versuchen? (ja/nein): ").strip().lower()
        if nochmal != "ja":
            return


#US 4

def kategorien_anzeigen():
    if len(kategorien_liste) == 0:
        print("Es sind noch keine Kategorien erfasst.")
        return

    print("Aktuelle Kategorien:")
    nummer = 1
    for kategorie in kategorien_liste:
        print(f"  {nummer}. {kategorie}")
        nummer = nummer + 1

#prüft, ob eine Kategorie noch Anteile zugewiesen hat
def kategorie_offene_anteile(kategorie):
    for rechnung in rechnungen_data.rechnungen_liste:
        if rechnung["kategorie"].lower() == kategorie.lower() and "offen" in rechnung["bezahlstatus"].values():
            return True
    return False

#löscht eine Kategorie und überprüft den Input + Suche, ob Kategorie noch offene Anteile hat
def kategorien_löschen():
    while True:
        name = input("Welche Kategorie soll gelöscht werden? ").strip()
        gefunden = kategorie_existiert(name)

        if name == "":
            print("Fehler: Ein leerer Name wird nicht übernommen.")
        elif gefunden == False:
            print(f"Die Kategorie '{name}' exisitiert nicht.")
        elif kategorie_offene_anteile(gefunden):
            print(f"Fehler: Die Kategorie '{name}' hat noch offene Rechnungen zugewiesen und kann nicht gelöscht werden.")
        else:
            kategorien_liste.remove(gefunden)
            if kategorien_speichern():
                print(f"Die Kategorie'{name}' wurde erfolgreich gelöscht.")
            else:
                kategorien_liste.append(gefunden)
            return
    
        nochmal = input("Nochmals versuchen? (ja/nein): ").strip().lower()
        if nochmal != "ja":
            return

#Umbennen-Funktion muss noch eingebaut werden
def kategorie_umbenennen():
    while True:
        alter_name = input("Welche Kategorie soll umbenannt werden? ").strip()
        gefunden = kategorie_existiert(alter_name)
    
        if alter_name == "":
            print("Fehler: Ein leerer Name wird nicht übernommen.")
        elif gefunden == False:
            print(f"Die Kategorie '{alter_name}' exisitiert nicht.")
        else: 
            if kategorie_offene_anteile(gefunden):
                print(f"Warnung: Die Kategorie '{alter_name}' hat noch offene Anteile zugewiesen!")
                wahl = input("Fortfahren? (ja/nein): ").strip().lower()
                if wahl != "ja":
                    return
            
            neuer_name = input("Wie lautet der neue Name? ").strip()
            vorhanden = kategorie_existiert(neuer_name)
            if neuer_name == "":
                print("Fehler: Ein leerer Name wird nicht übernommen.")
                return
            if vorhanden != False and vorhanden != gefunden:
                print(f"Fehler: Die Kategorie '{neuer_name}' gibt es bereits.")
                return

            kategorien_liste[kategorien_liste.index(gefunden)] = neuer_name
            if kategorien_speichern():
                # Kategorie auch in den bestehenden Rechnungen umbenennen,
                # damit das Löschverbot aus US4 weiterhin greift
                for rechnung in rechnungen_data.rechnungen_liste:
                    if rechnung["kategorie"] == gefunden:
                        rechnung["kategorie"] = neuer_name
                rechnungen_data.rechnungen_speichern()
                print(f"Die Kategorie '{alter_name}' wurde erfolgreich geändert zu '{neuer_name}'.")
            else:
                kategorien_liste[kategorien_liste.index(neuer_name)] = gefunden
        
        nochmal = input("Nochmals versuchen? (ja/nein): ").strip().lower()
        if nochmal != "ja":
            return


if __name__ == "__main__":
    # Nur zum Testen: python -m logic.kategorien_logic
    kategorien_laden()
    kategorie_anlegen()
    print("Aktuelle Kategorien:", kategorien_liste)
