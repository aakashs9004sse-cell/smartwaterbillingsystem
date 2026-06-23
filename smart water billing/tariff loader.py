import json

def load_tariff():
    try:
        with open("tariff_config.json","r") as file:
            data=json.load(file)
            return data
    except json.JSONDecodeError:
        print("Invalid JSON File")
        return {}