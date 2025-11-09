#!/usr/bin/env python3
import os
import time
import threading
import signal
import RPi.GPIO as GPIO
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from flask import Flask, render_template_string
import webstatus

# --- Einstellungen ---
XML_FILE = "strompreise.xml"
GPIO_PIN = 17
CHECK_INTERVAL = 60
STOP_FILE = "stop.txt"
WEB_PORT = 8080

# --- GPIO Setup ---
GPIO.setmode(GPIO.BCM)
GPIO.setup(GPIO_PIN, GPIO.OUT)
GPIO.output(GPIO_PIN, GPIO.HIGH)   # Relais AUS beim Start (low-active)

# --- Globale Variablen ---
stromtabelle = {}
last_mtime = None
running = True
aktueller_slot = "??:??"
aktueller_status = False
last_update = None


# --- Signal Handler ---
def signal_handler(sig, frame):
    global running
    running = False
    print("\nBeende Script...")
signal.signal(signal.SIGINT, signal_handler)

# --- XML Default Tabelle ---
def create_default_table():
    root = ET.Element("strompreise")
    t = datetime.strptime("00:00", "%H:%M")
    for _ in range(96):
        ET.SubElement(root, "slot", zeit=t.strftime("%H:%M"), status="teuer")
        t += timedelta(minutes=15)
    tree = ET.ElementTree(root)
    tree.write(XML_FILE, encoding="utf-8", xml_declaration=True)
    print(f"Neue XML-Datei '{XML_FILE}' erstellt.")

# --- Tabelle laden ---
def load_table():
    global stromtabelle, last_mtime
    try:
        mtime = os.path.getmtime(XML_FILE)
        if last_mtime is None or mtime != last_mtime:
            tree = ET.parse(XML_FILE)
            root = tree.getroot()
            new_table = {}
            for slot in root.findall("slot"):
                zeit = slot.get("zeit")
                status = slot.get("status").lower()
                new_table[zeit] = status in ("1", "true", "ja", "günstig")
            stromtabelle = new_table
            last_mtime = mtime
            print(f"Tabelle neu geladen: {len(stromtabelle)} Einträge")
    except FileNotFoundError:
        create_default_table()
        load_table()
    except Exception as e:
        print(f"Fehler beim Laden der Tabelle: {e}")

# --- Funktion: aktuellen Slot bestimmen ---
def current_slot():
    now = datetime.now()
    minute = (now.minute // 15) * 15
    slot = f"{now.hour:02d}:{minute:02d}"
    return slot

# --- Hauptfunktion ---
def control_loop():
    global aktueller_slot, aktueller_status, last_update
    load_table()

    while running:
        slot = current_slot()
        status = stromtabelle.get(slot, False)

        aktueller_slot = slot
        aktueller_status = status
        last_update = datetime.now()

        # Relais schalten:
        if status:
            GPIO.output(GPIO_PIN, GPIO.LOW)   # EIN
        else:
            GPIO.output(GPIO_PIN, GPIO.HIGH)  # AUS

        # 🔥 Webserver-Modul updaten:
        webstatus.update_status(
            slot=slot,
            preis="günstig" if status else "teuer",
            relais=status,
            update=last_update.strftime("%H:%M:%S"),
        )

        time.sleep(CHECK_INTERVAL)

    GPIO.cleanup()


if __name__ == "__main__":
    # Startet Flask in eigenem Thread:
    web_thread = threading.Thread(
        target=webstatus.start_webserver,
        daemon=True
    )
    web_thread.start()

    # Rest läuft wie bisher:
    control_loop()