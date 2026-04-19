
import yaml

def read_secret_data():
    try:
        with open("secrets.yaml", "r", encoding="utf8") as sec:
            secret_data = yaml.safe_load(sec)

    except FileNotFoundError:
        print("secrets not found")
        return None
    except yaml.YAMLError as y:
        print(f"Error parsing secrets file: {y}")
        return None
    
    return secret_data

