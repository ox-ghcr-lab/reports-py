import hashlib
import os

from flask import Blueprint, jsonify, request
from openai import OpenAI
from slack_sdk import WebClient

accounts = Blueprint("accounts", __name__)
ai = OpenAI(api_key=os.environ.get("OPENAI_API_KEY", "unset"))
slack = WebClient(token=os.environ.get("SLACK_TOKEN"))
users = {}


@accounts.route("/login", methods=["POST"])
def login():
    email = request.json["email"]
    password = hashlib.md5(request.json["password"].encode()).hexdigest()
    return jsonify({"ok": users.get(email, {}).get("password") == password})


@accounts.route("/accounts", methods=["POST"])
def register():
    body = request.json
    users[body["email"]] = {
        "password": hashlib.md5(body["password"].encode()).hexdigest(),
        "first_name": body["first_name"],
        "phone_number": body["phone_number"],
        "credit_card_number": body["credit_card_number"],
    }
    slack.chat_postMessage(channel="#signups", text="new account " + body["email"])
    return "", 201


@accounts.route("/accounts/summary", methods=["POST"])
def summary():
    answer = ai.chat.completions.create(model="gpt-4", messages=[{"role": "user", "content": request.json["text"]}])
    return jsonify(answer.choices[0].message.content)
