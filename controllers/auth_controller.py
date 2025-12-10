from flask import Blueprint, render_template, request, jsonify, session, redirect
from models.user_model import UserModel
from werkzeug.security import generate_password_hash
import os
from werkzeug.utils import secure_filename

auth_bp = Blueprint("auth_bp", __name__)

# Dossier avatars
AVATAR_FOLDER = "static/uploads/avatars/"
os.makedirs(AVATAR_FOLDER, exist_ok=True)


# =========================
# PAGE LOGIN (HOME)
# =========================
@auth_bp.route("/")
def index():
    return render_template("login.html")


# =========================
# PAGE REGISTER (GET)
# =========================
@auth_bp.route("/register", methods=["GET"])
def register_page():
    return render_template("register.html")


# =========================
# REGISTER (POST)
# =========================
@auth_bp.route("/register", methods=["POST"])
def register_post():

    username = request.form.get("username")
    birthdate = request.form.get("birthdate")
    email = request.form.get("email")
    password = request.form.get("password")
    bio = request.form.get("bio") or ""

    avatar_file = request.files.get("avatar")

    # Vérif email existe déjà
    if UserModel.get_by_email(email):
        return jsonify({"success": False, "message": "Cet email existe déjà."}), 400

    hashed_password = generate_password_hash(password)

    # Avatar par défaut
    avatar_url = "/static/img/default_avatar.png"

    # Upload avatar
    if avatar_file and avatar_file.filename != "":
        ext = avatar_file.filename.rsplit(".", 1)[-1].lower()
        filename = f"{username.replace(' ', '_')}_avatar.{ext}"
        save_path = os.path.join(AVATAR_FOLDER, filename)
        avatar_file.save(save_path)
        avatar_url = f"/static/uploads/avatars/{filename}"

    # Création user
    user_id = UserModel.create_user(
        username=username,
        email=email,
        password_hash=hashed_password,
        birthdate=birthdate,
        bio=bio,
        avatar_url=avatar_url
    )

    # Mise en session
    session["user_id"] = user_id
    session["username"] = username
    session["email"] = email

    # Objet user unifié (utilisé par /spot, feed, etc.)
    session["user"] = {
        "id": user_id,
        "username": username,
        "email": email,
        "avatar_url": avatar_url
    }

    return jsonify({"success": True}), 200


# =========================
# LOGIN (GET)
# =========================
@auth_bp.route("/login", methods=["GET"])
def login_get():
    return render_template("login.html")


# =========================
# LOGIN (POST)
# =========================
@auth_bp.route("/login", methods=["POST"])
def login_post():

    data = request.get_json() or {}
    email = data.get("email")
    password = data.get("password")

    user = UserModel.check_credentials(email, password)

    if not user:
        return jsonify({
            "success": False,
            "message": "Email ou mot de passe incorrect"
        }), 401

    # Mise en session
    session["user_id"] = user["id_user"]
    session["username"] = user["username"]
    session["email"] = user["email"]

    # Objet "user" unifié (clé que tu utilises dans /spot)
    session["user"] = {
        "id": user["id_user"],
        "username": user["username"],
        "email": user["email"],
        "avatar_url": user.get("avatar_url", "/static/img/default_avatar.png")
    }

    return jsonify({
        "success": True,
        "user": session["user"]
    }), 200


# =========================
# LOGOUT
# =========================
@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect("/")
