import mysql.connector

def obtener_conexion():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",           # En XAMPP por defecto viene vacío
        database="web_site_db" # El nombre de tu BD en phpMyAdmin
    )