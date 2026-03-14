import os
import psycopg2
from dotenv import load_dotenv


# Load environment variables from .env file
load_dotenv()


# ----- Database connection parameters---
def db_connection():
    """"
    Etablir une connexion à la base de données PostgreSQL,  
     en utilisant les paramètres définis dans le fichier .env.

    Returns:
        connection: Un objet de connexion à la base de données PostgreSQL.
""" 
    return psycopg2.connect(  
                host=os.getenv("DB_HOST"),
                port=os.getenv("DB_PORT"),
                dbname=os.getenv("DB_NAME"),
                user=os.getenv("DB_USER"),
                password=os.getenv("DB_PASSWORD")
    )


if __name__ == "__main__":
    
    try:
        with db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
                print("Connexion OK:", cur.fetchone())
    except Exception as e:
        print("Erreur de connexion:", e)