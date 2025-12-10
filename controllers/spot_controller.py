from flask import Blueprint, render_template, session, redirect

spot_bp = Blueprint("spot_bp", __name__)

@spot_bp.route("/spot", methods=["GET"])
def spot_page():
    if "user" not in session:
        return redirect("/login")

    return render_template("spot.html", user=session["user"])
