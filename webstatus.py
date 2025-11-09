# webstatus.py
from flask import Flask, render_template_string

app = Flask(__name__)

# Globale Variablen, die vom Hauptskript aktualisiert werden
status_data = {
    "slot": "??:??",
    "preis": "unbekannt",
    "relais": False,
    "update": "n/a"
}

HTML_PAGE = """
<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <title>Status</title>
    <meta http-equiv="refresh" content="5">
</head>
<body>
    <h1>Strompreis & Relais Status</h1>
    <p>Aktueller Slot: {{ slot }}</p>
    <p>Preis: {{ preis }}</p>
    <p>Relais: {% if relais %}EIN{% else %}AUS{% endif %}</p>
    <p>Update: {{ update }}</p>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_PAGE, **status_data)


def start_webserver(port=8080):
    """
    Wird vom Hauptskript aufgerufen.
    """
    app.run(
        host="0.0.0.0",
        port=port,
        debug=False,
        use_reloader=False
    )


def update_status(slot, preis, relais, update):
    """
    Hauptskript übergibt Daten an das Webmodul.
    """
    status_data["slot"] = slot
    status_data["preis"] = preis
    status_data["relais"] = relais
    status_data["update"] = update
