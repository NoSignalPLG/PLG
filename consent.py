import json
import os

CONSENT_FILE = "consent.json"


def load_consent():
    try:
        with open(CONSENT_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            return data
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        pass
    return {}


def save_consent(key, value):
    data = load_consent()
    data[key] = bool(value)
    try:
        with open(CONSENT_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except OSError:
        pass


def ask_pledge(key, body, declined_msg, remember=True):
    if remember:
        data = load_consent()
        if data.get(key) is True:
            return True
        if data.get(key) is False:
            print(f"\nYou previously declined the pledge for this game ({key}).")
            print("Delete consent.json to be asked again.")
            return False

    print(body)
    while True:
        ans = input("\nDo you agree? (yes/no): ").strip().lower()
        if ans in ("yes", "y"):
            if remember:
                save_consent(key, True)
            return True
        if ans in ("no", "n"):
            if remember:
                save_consent(key, False)
            print(declined_msg)
            return False
        print("please answer yes or no")