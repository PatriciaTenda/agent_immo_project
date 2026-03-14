# --- Imports des librairies necessaires ---
from psycopg2 import Error
from .connection import db_connection

# --- Enregistrer un message de chat dans la base de données ---
def save_chat_message(session_id: str, content: str, role: str) -> int:
    """
    Enregistre un message de chat dans la base de données.

    Args:
        session_id (str): Identifiant de la session de chat.
        content (str): Contenu du message à enregistrer.
        role (str): Rôle de l'auteur du message (ex: "user", "assistant").
    """
    if role not in {"user", "assistant"}:
        raise ValueError("Le rôle doit être 'user' ou 'assistant'.")
    
    conn = None
    try:
        with db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                        INSERT INTO chat_messages(session_id, role, content)
                        VALUES(%s,%s, %s )
                        RETURNING id

                    """, 
                    (session_id, role, content)
                )
                message_id = cur.fetchone()[0]  # Récupérer l'ID du message inséré (optionnel)
            conn.commit()
            return message_id
    except Error as e:
        if conn:
            conn.rollback()            
        raise RuntimeError(f"Erreur lors de l'enregistrement du message : {e}") from e
    finally:
        if conn:
            conn.close()


# --- Recuper tous les messages par session_id ---
def get_chat_messages_by_session_id(session_id: str) -> list[dict[str, str]]:
    """
        Récupère tous les messages du chat associé à un session_id donné.
        
    Args:
        session_id (str): Identifiant de la session de chat.

    Returns:
        list[dict[str, str]]: Liste des messages de chat associés au session_id, ou une liste vide si aucun message n'est trouvé.
    """
    if not session_id:
        raise ValueError("Le session_id ne peut pas être vide.")
    
    conn = None
    try:
        with db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT id, session_id, role, content, created_at FROM chat_messages 
                    WHERE session_id = %s
                    ORDER BY created_at ASC
                    """, 
                    (session_id,)
                )
                rows = cur.fetchall()  # Récupérer le contenu de tous les messages associés au session_id
            conn.commit()
            return [
                {
                    "id": row[0],
                    "session_id": row[1],
                    "role": row[2],
                    "content": row[3],
                    "created_at": row[4]
                } for row in rows
            ]
    except Error as e :
        if conn:
            conn.rollback()
        raise RuntimeError(f"Erreur lors de la récupération du message : {e}") from e
    finally:
        if conn:
            conn.close()
    

# ---- Récupère l'historique des messages-----
def get_history_for_agent(session_id: str)-> list[dict[str,str]]:
    """
        Foction qui récupère l'historique des échanges comprehensible par l'agent langchain
    args:
        session_id: l'id de la session du chat
    
    returns:
        list[dict[str, str]] : liste de dictionnaire contenant le role et le content liée à une session de chat, format attendu  par l'agent langchain
    """
    if not session_id:
        raise ValueError("Le session_id ne doit pas être vide")

    conn = None
    try:
        with db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                        SELECT role, content  FROM chat_messages
                        WHERE session_id = %s
                        ORDER BY created_at ASC
                    """,
                    (session_id,)
                )
                rows = cur.fetchall()
            conn.commit()
            return [
                {
                    "role": row[0], 
                    "content" : row[1]
                } for row in rows
            ]
    except Error as e:
        if conn:
            conn.rollback()
        raise RuntimeError(f"Erreur de connexion {e}") from e
    
    finally:
        if conn:
            conn.close()