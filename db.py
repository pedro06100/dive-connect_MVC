import mysql.connector
from mysql.connector import Error



def get_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="Caramel06",
            database="dive_connect",
            port=3306
        )
        return connection

    except Error as e:
        print("Erreur connexion MySQL :", e)
        return None


# ---------------------------------------------------------------------
# Fonction officielle utilisée dans les modèles
# ---------------------------------------------------------------------
def get_db():
    """Retourne une connexion MySQL active"""
    return get_connection()
