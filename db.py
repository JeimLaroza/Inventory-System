import mysql.connector
from mysql.connector import Error
import json
import os
import sys
from datetime import datetime


DEFAULT_DB_CONFIG = {
    "host": "192.168.0.107",
    "fallback_hosts": ["localhost", "127.0.0.1"],
    "port": 3305,
    "user": "admin",
    "password": "Inventory1234",
    "database": "inventory_system",
}


def _config_paths():
    paths = []
    if getattr(sys, "frozen", False):
        paths.append(os.path.join(os.path.dirname(sys.executable), "db_config.json"))
    paths.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "db_config.json"))
    return paths


def _load_db_config():
    config = DEFAULT_DB_CONFIG.copy()
    for path in _config_paths():
        if not os.path.exists(path):
            continue
        try:
            with open(path, "r", encoding="utf-8") as file:
                config.update(json.load(file))
            break
        except Exception as e:
            print(f"Database config load error ({path}): {e}")
    return config


def _log_db_event(message):
    try:
        base_dir = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))
        log_path = os.path.join(base_dir, "db_connection.log")
        with open(log_path, "a", encoding="utf-8") as file:
            file.write(f"{datetime.now():%Y-%m-%d %H:%M:%S} {message}\n")
    except Exception:
        pass

#Coder: Jeim Stoffel V. Laroza
def get_connection():
    config = _load_db_config()
    hosts = [config["host"]]
    hosts.extend(config.get("fallback_hosts", []))
    hosts = list(dict.fromkeys(hosts))

    last_error = None
    for host in hosts:
        try:
            _log_db_event(
                f"Connecting to {config['user']}@{host}:{config['port']}/{config['database']}"
            )
            conn = mysql.connector.connect(
                host=host,
                port=int(config["port"]),
                user=config["user"],
                password=config["password"],
                database=config["database"],
                connection_timeout=5,
            )

            if conn.is_connected():
                print(f"Database connection successful: {host}")
                _log_db_event(f"Database connection successful: {host}")
            return conn
        except Error as e:
            last_error = e
            print(f"Database connection error ({host}): {e}")
            _log_db_event(f"Database connection error ({host}): {e}")

    return None
