from db import get_db
from werkzeug.security import check_password_hash


class UserModel:

    # -----------------------------------------
    # Récupérer un user par email
    # -----------------------------------------
    @staticmethod
    def get_by_email(email):
        conn = get_db()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cur.fetchone()
        cur.close()
        conn.close()
        return user

    # -----------------------------------------
    # Vérifier identifiants (LOGIN)
    # -----------------------------------------
    @staticmethod
    def check_credentials(email, password):
        user = UserModel.get_by_email(email)
        if not user:
            return None

        if not check_password_hash(user["password_hash"], password):
            return None

        return user

    # -----------------------------------------
    # Créer un utilisateur
    # -----------------------------------------
    @staticmethod
    def create_user(username, email, password_hash, birthdate, bio, avatar_url):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO users (username, email, password_hash, birthdate, bio, avatar_url)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (username, email, password_hash, birthdate, bio, avatar_url))
        conn.commit()
        user_id = cur.lastrowid
        cur.close()
        conn.close()
        return user_id

    # -----------------------------------------
    # Récupérer un utilisateur par ID
    # -----------------------------------------
    @staticmethod
    def get_by_id(user_id):
        conn = get_db()
        cur = conn.cursor(dictionary=True)
        cur.execute("""
            SELECT 
                id_user,
                username,
                email,
                birthdate,
                bio,
                dive_level,
                avatar_url,
                cover_photo,
                created_at
            FROM users
            WHERE id_user = %s
        """, (user_id,))
        user = cur.fetchone()
        cur.close()
        conn.close()
        return user

    # -----------------------------------------
    # Galerie d’un utilisateur
    # -----------------------------------------
    @staticmethod
    def get_gallery(user_id):
        conn = get_db()
        cur = conn.cursor(dictionary=True)
        cur.execute("""
            SELECT 
                id_post,
                image_url AS image_path,
                content AS description,
                created_at
            FROM posts
            WHERE id_user = %s
            ORDER BY created_at DESC
        """, (user_id,))
        gallery = cur.fetchall()
        cur.close()
        conn.close()
        return gallery

    # -----------------------------------------
    # Mise à jour de la photo de couverture
    # -----------------------------------------
    @staticmethod
    def update_cover(user_id, cover_path):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            UPDATE users 
            SET cover_photo = %s
            WHERE id_user = %s
        """, (cover_path, user_id))
        conn.commit()
        cur.close()
        conn.close()

    # -----------------------------------------
    # Mise à jour avatar
    # -----------------------------------------
    @staticmethod
    def update_avatar(user_id, avatar_path):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            UPDATE users
            SET avatar_url = %s
            WHERE id_user = %s
        """, (avatar_path, user_id))
        conn.commit()
        cur.close()
        conn.close()


    # ======================================================
    #                   SYSTÈME DE FOLLOW
    # ======================================================

    # -----------------------------------------
    # FOLLOW user
    # -----------------------------------------
    @staticmethod
    def follow(follower_id, followed_id):
        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
            INSERT IGNORE INTO follows (follower_id, followed_id)
            VALUES (%s, %s)
        """, (follower_id, followed_id))

        conn.commit()
        cur.close()
        conn.close()

    # -----------------------------------------
    # UNFOLLOW user
    # -----------------------------------------
    @staticmethod
    def unfollow(follower_id, followed_id):
        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
            DELETE FROM follows 
            WHERE follower_id = %s AND followed_id = %s
        """, (follower_id, followed_id))

        conn.commit()
        cur.close()
        conn.close()

    # -----------------------------------------
    # Tester si un utilisateur suit un autre
    # -----------------------------------------
    @staticmethod
    def is_following(follower_id, followed_id):
        conn = get_db()
        cur = conn.cursor(dictionary=True)

        cur.execute("""
            SELECT id 
            FROM follows
            WHERE follower_id = %s AND followed_id = %s
        """, (follower_id, followed_id))

        result = cur.fetchone()

        cur.close()
        conn.close()

        return result is not None

    # -----------------------------------------
    # Compte FOLLOWERS = personnes qui me suivent
    # -----------------------------------------
    @staticmethod
    def count_followers(user_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "SELECT COUNT(*) FROM follows WHERE followed_id = %s",
            (user_id,)
        )
        result = cur.fetchone()[0]
        cur.close()
        conn.close()
        return result

    # -----------------------------------------
    # Compte FOLLOWING = personnes que je suis
    # -----------------------------------------
    @staticmethod
    def count_following(user_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "SELECT COUNT(*) FROM follows WHERE follower_id = %s",
            (user_id,)
        )
        result = cur.fetchone()[0]
        cur.close()
        conn.close()
        return result
    @staticmethod
    def get_following(user_id):
        conn = get_db()
        cur = conn.cursor(dictionary=True)

        cur.execute("""
        SELECT 
            u.id_user,
            u.username,
            u.avatar_url
        FROM follows f
        JOIN users u ON u.id_user = f.followed_id
        WHERE f.follower_id = %s
    """, (user_id,))

        result = cur.fetchall()
        cur.close()
        conn.close()
        return result
