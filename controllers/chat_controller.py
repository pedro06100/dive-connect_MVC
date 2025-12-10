from quart import Blueprint, websocket, session
import json
import datetime

# Blueprint pour le chat
chat_bp = Blueprint("chat", __name__)

# Ensemble des clients WebSocket connectés
clients = set()


@chat_bp.websocket("/ws/chat")
async def chat_socket():
    """
    WebSocket de chat en temps réel (Quart)
    URL : ws://.../ws/chat
    """
    # Récupération de l'objet websocket courant
    ws = websocket._get_current_object()
    clients.add(ws)

    try:
        while True:
            # On attend un message du client (JSON)
            data = await websocket.receive()
            if not data:
                break

            payload = json.loads(data)

            message = {
                "username": session.get("username", "Invité"),
                "avatar": session.get("avatar_url", "/static/img/default_avatar.png"),
                "time": datetime.datetime.now().strftime("%H:%M"),
                "text": payload.get("text", "")
            }

            msg_str = json.dumps(message)

            # Broadcast à tous les clients connectés
            for client in list(clients):
                try:
                    await client.send(msg_str)
                except Exception:
                    clients.discard(client)

    except Exception:
        # En dev on peut logguer l’erreur si besoin
        pass
    finally:
        clients.discard(ws)
