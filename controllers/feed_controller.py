from flask import Blueprint, render_template, request, jsonify, session, redirect
from models.user_model import UserModel
from models.post_model import PostModel
import os
from werkzeug.utils import secure_filename
from db import get_db  

feed_bp = Blueprint("feed", __name__)

# Dossier d’upload des photos de posts
POSTS_FOLDER = "static/uploads/posts/"
os.makedirs(POSTS_FOLDER, exist_ok=True)


# =========================
# PAGE FEED (GET)
# =========================
@feed_bp.route("/feed")
def feed_page():
    if "user_id" not in session:
        return redirect("/")

    # Récupération user connecté
    user = UserModel.get_by_id(session["user_id"])

    # Récupération des posts enrichis (likes + commentaires)
    posts = PostModel.get_all_posts()

    # Historique du chat
    messages = get_chat_messages()

    # 🔥 IMPORTANT : On passe la fonction is_following au template
    return render_template(
        "feed.html",
        user=user,
        posts=posts,
        messages=messages,
        is_following=UserModel.is_following  # 🔥 Correction principale
    )


# =========================
# FOLLOW USER
# =========================
@feed_bp.route("/follow/<int:user_id>", methods=["POST"])
def follow_user(user_id):
    if "user_id" not in session:
        return redirect("/")

    follower_id = session["user_id"]

    # On évite de suivre soi-même
    if follower_id == user_id:
        return redirect("/feed")

    UserModel.follow(follower_id, user_id)

    return redirect(request.referrer or "/feed")


# =========================
# UNFOLLOW USER
# =========================
@feed_bp.route("/unfollow/<int:user_id>", methods=["POST"])
def unfollow_user(user_id):
    if "user_id" not in session:
        return redirect("/")

    follower_id = session["user_id"]

    UserModel.unfollow(follower_id, user_id)

    return redirect(request.referrer or "/feed")


# =========================
# CREATION POST (POST)
# =========================
@feed_bp.route("/create_post", methods=["POST"])
def create_post():
    if "user_id" not in session:
        return jsonify({"success": False, "message": "Non connecté"}), 403

    content = request.form.get("content")
    image_file = request.files.get("image")

    image_url = None

    # Upload image si présente
    if image_file and image_file.filename.strip() != "":
        filename = secure_filename(image_file.filename)
        save_path = os.path.join(POSTS_FOLDER, filename)
        image_file.save(save_path)
        image_url = f"/static/uploads/posts/{filename}"

    # Création du post
    PostModel.create_post(
        user_id=session["user_id"],
        content=content,
        image_url=image_url
    )

    return jsonify({"success": True}), 200


# =========================
# LIKE / UNLIKE (POST)
# =========================
@feed_bp.route("/toggle_like", methods=["POST"])
def toggle_like():
    if "user_id" not in session:
        return jsonify({"success": False, "message": "Non connecté"}), 403

    user_id = session["user_id"]
    data = request.get_json() or {}
    post_id = data.get("post_id")

    if not post_id:
        return jsonify({"success": False, "message": "post_id manquant"}), 400

    liked = PostModel.toggle_like(post_id, user_id)

    return jsonify({"success": True, "liked": liked})


# =========================
# AJOUT COMMENTAIRE (POST)
# =========================
@feed_bp.route("/add_comment", methods=["POST"])
def add_comment():
    if "user_id" not in session:
        return jsonify({"success": False, "message": "Non connecté"}), 403

    post_id = request.form.get("post_id")
    comment = request.form.get("comment", "").strip()

    if not post_id or not comment:
        return jsonify({"success": False, "message": "Données invalides"}), 400

    PostModel.add_comment(
        post_id=post_id,
        user_id=session["user_id"],
        comment=comment
    )

    return jsonify({"success": True}), 200


# =========================
# SHARE POST (POST)
# =========================
@feed_bp.route("/share_post", methods=["POST"])
def share_post():
    if "user_id" not in session:
        return jsonify({"success": False}), 403

    data = request.get_json() or {}
    post_id = data.get("post_id")

    if not post_id:
        return jsonify({"success": False, "message": "post_id manquant"}), 400

    PostModel.share_post(
        user_id=session["user_id"],
        original_post_id=post_id
    )

    return jsonify({"success": True}), 200



# =========================
# HISTORIQUE CHAT (BDD)
# =========================
def get_chat_messages(room="general"):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT username, avatar_url, content AS text,
        DATE_FORMAT(created_at, '%H:%i') AS time
        FROM messages
        WHERE room=%s
        ORDER BY created_at ASC
        LIMIT 100
    """, (room,))

    messages = cursor.fetchall()
    cursor.close()
    conn.close()
    return messages


@feed_bp.route("/load_messages")
def load_messages():
    room = request.args.get("room", "general")
    messages = get_chat_messages(room)
    return jsonify(messages)


@feed_bp.route("/suivis")
def suivis_page():
    if "user_id" not in session:
        return redirect("/")

    user = UserModel.get_by_id(session["user_id"])
    following = UserModel.get_following(user["id_user"])

    return render_template(
        "suivis.html",
        user=user,
        following=following
    )
