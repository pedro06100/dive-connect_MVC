from flask import Flask
from controllers.auth_controller import auth_bp
from controllers.feed_controller import feed_bp
from controllers.profile_controller import profile_bp
from controllers.spot_controller import spot_bp

app = Flask(__name__)
app.secret_key = "unsupercle"

#Blueprints Flask (pages, API, feed, profil, register/login)
app.register_blueprint(auth_bp)
app.register_blueprint(feed_bp)
app.register_blueprint(profile_bp)
app.register_blueprint(spot_bp)





if __name__ == "__main__":
    print("Serveur Flask (site web) démarré sur http://127.0.0.1:5000")
    app.run(debug=True)
