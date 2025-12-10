from flask import Blueprint, render_template, session, redirect, request, jsonify
from werkzeug.utils import secure_filename
import os

from database import get_db
from models.user_model import UserModel

profile_bp = Blueprint("profile", __name__)

# ============================================================
#   PAGE PROFIL PERSONNEL
# ============================================================
@profile_bp.route("/profile")
def profile_page():
    if "user_id" not in session:
        return redirect("/")

    user_id = session["user_id"]
    user = UserModel.get_by_id(user_id)

    if not user:
        return redirect("/")

    gallery = UserModel.get_gallery(user_id)

    followers = UserModel.count_followers(user_id)
    following = UserModel.count_following(user_id)

    return render_template(
        "profile.html",
        active_page="profile",
        user=user,
        gallery=gallery,
        followers=followers,
        following=following
    )


# ============================================================
#   PAGE PROFIL PUBLIC
# ============================================================
@profile_bp.route("/profile/<int:id_user>")
def profile_public(id_user):
    user = UserModel.get_by_id(id_user)
    if not user:
        return "Utilisateur introuvable", 404

    gallery = UserModel.get_gallery(id_user)

    followers = UserModel.count_followers(id_user)
    following = UserModel.count_following(id_user)

    return render_template(
        "profile.html",
        active_page="profile",
        user=user,
        gallery=gallery,
        followers=followers,
        following=following
    )


# ============================================================
#   UPLOAD COVER
# ============================================================
@profile_bp.route("/profile/update_cover", methods=["POST"])
def update_cover():
    if "user_id" not in session:
        return jsonify({"success": False, "message": "Non connecté"}), 403

    file = request.files.get("cover_photo")
    if not file:
        return jsonify({"success": False, "message": "Aucun fichier reçu"}), 400

    filename = secure_filename(file.filename)
    upload_dir = "static/uploads/covers"
    os.makedirs(upload_dir, exist_ok=True)
    filepath = os.path.join(upload_dir, filename)
    file.save(filepath)

    UserModel.update_cover(session["user_id"], filepath)

    return jsonify({"success": True, "new_cover_url": "/" + filepath.replace("\\", "/")})


# ============================================================
#   UPLOAD AVATAR
# ============================================================
@profile_bp.route("/profile/update_avatar", methods=["POST"])
def update_avatar():
    if "user_id" not in session:
        return jsonify({"success": False, "message": "Non connecté"}), 403

    file = request.files.get("avatar_photo")
    if not file:
        return jsonify({"success": False, "message": "Aucun fichier reçu"}), 400

    filename = secure_filename(file.filename)
    upload_dir = "static/uploads/avatars"
    os.makedirs(upload_dir, exist_ok=True)
    filepath = os.path.join(upload_dir, filename)
    file.save(filepath)

    UserModel.update_avatar(session["user_id"], filepath)

    return jsonify({"success": True, "new_avatar_url": "/" + filepath.replace("\\", "/")})


# ============================================================
#   UPDATE INFORMATIONS PROFIL
# ============================================================
@profile_bp.route("/profile/update", methods=["POST"])
def update_profile():
    if "user_id" not in session:
        return jsonify({"success": False, "message": "Non connecté"}), 403

    data = request.get_json()

    conn = get_db()
    cursor = conn.cursor()

    query = """
        UPDATE users SET
            location = %s,
            divelevel = %s,
            certification = %s,
            total_dives = %s,
            speciality = %s,
            bio = %s
        WHERE id_user = %s
    """

    cursor.execute(query, (
        data.get("location"),
        data.get("divelevel"),
        data.get("certification"),
        data.get("total_dives"),
        data.get("speciality"),
        data.get("bio"),
        session["user_id"]
    ))

    conn.commit()
    cursor.close()

    return jsonify({"success": True})


# ============================================================
#   SEARCH UTILISATEURS
# ============================================================
@profile_bp.route("/profile/search", methods=["GET"])
def search_users():
    query = request.args.get("q", "").strip()

    if not query:
        return jsonify([])

    db = get_db()
    cursor = db.cursor(dictionary=True)

    sql = """
        SELECT id_user AS id, username, avatar_url
        FROM users
        WHERE username LIKE %s
        ORDER BY username ASC
        LIMIT 10
    """

    cursor.execute(sql, (f"%{query}%",))
    results = cursor.fetchall()

    cursor.close()
    db.close()

    return jsonify(results)
