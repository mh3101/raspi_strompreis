# -*- coding: utf-8 -*-
#!/usr/bin/env python3
"""
raspi_wechselrichter_xmleditor.py
Bearbeiten einer xml-Datei mit Auswahl der Uhrzeit in 15min-Schritten zum Eintragen von Status teuer oder günstig
"""
import os
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta

XML_FILE = "strompreise.xml"

def ensure_table():
    if not os.path.exists(XML_FILE):
        root = ET.Element("strompreise")
        t = datetime.strptime("00:00", "%H:%M")
        for _ in range(96):
            ET.SubElement(root, "slot", zeit=t.strftime("%H:%M"), status="teuer")
            t += timedelta(minutes=15)
        tree = ET.ElementTree(root)
        tree.write(XML_FILE, encoding="utf-8", xml_declaration=True)
        print(f"Neue XML-Datei '{XML_FILE}' erstellt.")

def load_table():
    tree = ET.parse(XML_FILE)
    root = tree.getroot()
    table = {}
    for slot in root.findall("slot"):
        zeit = slot.get("zeit")
        status = slot.get("status").lower()
        table[zeit] = status
    return table

def save_table(table):
    root = ET.Element("strompreise")
    for zeit in sorted(table.keys()):
        ET.SubElement(root, "slot", zeit=zeit, status=table[zeit])
    tree = ET.ElementTree(root)
    tree.write(XML_FILE, encoding="utf-8", xml_declaration=True)

def show_table(table):
    print("\nAktuelle Strompreis-Tabelle (günstig/teuer):")
    zeiten = sorted(table.keys())
    for i, zeit in enumerate(zeiten, 1):
        print(f"{zeit:>5}  →  {table[zeit]}")
        if i % 12 == 0:  # nach 3 Stunden eine Leerzeile
            print()
    print()

def edit_slot(table):
    zeit = input("Zeit im Format HH:MM (z.B. 14:30): ").strip()
    if zeit not in table:
        print("Ungültige Zeit. Bitte im 15-Minuten-Raster bleiben!")
        return
    neuer_status = input("Neuer Status (günstig/teuer): ").strip().lower()
    if neuer_status not in ("günstig", "teuer"):
        print("Ungültiger Status! Nur 'günstig' oder 'teuer'.")
        return
    table[zeit] = neuer_status
    print(f"Slot {zeit} geändert zu '{neuer_status}'.")

def main():
    ensure_table()
    table = load_table()

    while True:
        print("\n--- Strompreis-Editor ---")
        print("1) Tabelle anzeigen")
        print("2) Slot bearbeiten")
        print("3) Speichern")
        print("4) Beenden")
        choice = input("Auswahl: ").strip()

        if choice == "1":
            show_table(table)
        elif choice == "2":
            edit_slot(table)
        elif choice == "3":
            save_table(table)
            print("Änderungen gespeichert.")
        elif choice == "4":
            print("Beende Editor...")
            break
        else:
            print("Ungültige Eingabe!")

if __name__ == "__main__":
    main()
