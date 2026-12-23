import json
import os
import mysql.connector

def obtener_conexion():
    ruta_config = os.path.join(os.path.dirname(__file__), "db_config.json")
    with open(ruta_config, "r", encoding="utf-8-sig") as archivo:
        config = json.load(archivo)
    return mysql.connector.connect(
        host=config["host"],
        user=config["user"],
        password=config["password"],
        database=config["database"]
    )
