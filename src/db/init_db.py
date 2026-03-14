# Imports des librairies necessaires
from psycopg2 import Error
from .connection import db_connection

# Fonction d'initialisation de la base de données
def create_tables():
    """
    Crée les tables nécessaires dans la base de données PostgreSQL.
    """
    try:
        with db_connection() as conn:
            with conn.cursor() as cur:
                # Creation de la table "chat_messages"
                cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS chat_messages(
                        id SERIAL PRIMARY KEY,
                        session_id TEXT NOT NULL,
                        role TEXT NOT NULL,
                        content TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                    """
                ) 
                cur.execute(
                    """
                    CREATE INDEX IF NOT EXISTS idx_chat_messages_session_id
                    ON chat_messages(session_id)
                    """
                )
                conn.commit()
            print("Table créee avec succes")
    except Error as e:
        if conn:
            conn.rollback()
        print(f"Erreur init DB: {e}")
        raise
    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    create_tables()