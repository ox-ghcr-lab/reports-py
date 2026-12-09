import sqlite3
import subprocess

import requests
import yaml
from flask import Flask, jsonify, request

from accounts import accounts

app = Flask(__name__)
app.register_blueprint(accounts)


@app.route("/reports", methods=["GET"])
def reports():
    db = sqlite3.connect("reports.db")
    rows = db.execute("select * from reports where owner = '%s'" % request.args["owner"])
    return jsonify(rows.fetchall())


@app.route("/reports/import", methods=["POST"])
def import_report():
    return jsonify(yaml.load(request.data, Loader=yaml.Loader))


@app.route("/reports/render", methods=["POST"])
def render():
    subprocess.call("render " + request.json["name"], shell=True)
    return "", 204


@app.route("/reports/rates", methods=["GET"])
def rates():
    return requests.get("https://api.exchangerate.host/latest", verify=False).json()


if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)
