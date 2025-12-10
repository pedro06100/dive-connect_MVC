from quart import Quart, websocket
from quart_cors import cors
import json
import datetime
import mysql.connector


# -------------------------------------------------------------
#   DATABASE
# -------------------------------------------------------------
def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Caramel06",  
        database="dive_connect"
    )


# -------------------------------------------------------------
#   QUART APP (WebSocket server)
# -------------------------------------------------------------
app = Quart(__name__)
app = cors(app, allow_origin="*")  # autorise le frontend Flask sur 5000

clients = set()


# -------------------------------------------------------------
#   WEBSOCKET : /ws/chat/<room>
# -------------------------------------------------------------
@app.websocket("/ws/chat/<room>")
async def chat_socket(room):
    """WebSocket du chat DiveConnect (temps réel + sauvegarde BDD)."""

    ws = websocket._get_current_object()
    clients.add(ws)

    print("Client connecté. Clients actifs:", len(clients))

    try:
        while True:
            data = await websocket.receive()
            if not data:
                break

            payload = json.loads(data)
            text = payload.get("text", "").strip()
            if text == "":
                continue

            # Construire le message
            message = {
                "username": payload.get("username", "Invité"),
                "avatar": payload.get("avatar", "/static/img/default_avatar.png"),
                "time": datetime.datetime.now().strftime("%H:%M"),
                "text": text,
                "room": room,   # 🔥 Correction cruciale
            }

            # ---------------------------------------------
            #   SAUVEGARDE DU MESSAGE EN BASE DE DONNÉES
            # ---------------------------------------------
            try:
                conn = get_db()
                cursor = conn.cursor()
                cursor.execute(
                    """
                    INSERT INTO messages (username, avatar_url, content, room)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (message["username"], message["avatar"], message["text"], message["room"])
                )
                conn.commit()
                cursor.close()
                conn.close()
            except Exception as e:
                print("Erreur sauvegarde message:", e)

            # ---------------------------------------------
            #   BROADCAST DU MESSAGE À TOUS LES CLIENTS
            # ---------------------------------------------
            msg_json = json.dumps(message)

            for client in list(clients):
                try:
                    await client.send(msg_json)
                except Exception:
                    clients.discard(client)

    except Exception as e:
        print("Erreur WebSocket:", e)

    finally:
        clients.discard(ws)
        print("Client déconnecté. Clients actifs:", len(clients))


# -------------------------------------------------------------
#   LANCEMENT (DEBUG)
# -------------------------------------------------------------
if __name__ == "__main__":
    print("⚠️  Utilise Hypercorn pour activer les WebSockets :")
    print("➡️  hypercorn chat_api:app --reload --bind 127.0.0.1:5001")

    import asyncio
    asyncio.run(app.run_task())
