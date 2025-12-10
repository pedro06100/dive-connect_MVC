from db import get_db   # ✅ NOUVEL IMPORT


class PostModel:

    # ----------------------------------------------------
    # CREATE POST
    # ----------------------------------------------------
    @staticmethod
    def create_post(user_id, content, image_url):
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO posts (id_user, content, image_url)
            VALUES (%s, %s, %s)
        """, (user_id, content, image_url))

        conn.commit()
        cursor.close()
        conn.close()

    # ----------------------------------------------------
    # LIKE / UNLIKE
    # ----------------------------------------------------
    @staticmethod
    def toggle_like(post_id, user_id):
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id_like FROM likes
            WHERE id_post=%s AND id_user=%s
        """, (post_id, user_id))

        already = cursor.fetchone()

        if already:
            cursor.execute("""
                DELETE FROM likes
                WHERE id_post=%s AND id_user=%s
            """, (post_id, user_id))

            conn.commit()
            cursor.close()
            conn.close()
            return False

        cursor.execute("""
            INSERT INTO likes (id_post, id_user)
            VALUES (%s, %s)
        """, (post_id, user_id))

        conn.commit()
        cursor.close()
        conn.close()
        return True

    # ----------------------------------------------------
    # LIKE COUNT
    # ----------------------------------------------------
    @staticmethod
    def get_like_count(post_id):
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT COUNT(*) FROM likes WHERE id_post=%s
        """, (post_id,))

        count = cursor.fetchone()[0]

        cursor.close()
        conn.close()
        return count

    # ----------------------------------------------------
    # ADD COMMENT
    # ----------------------------------------------------
    @staticmethod
    def add_comment(post_id, user_id, comment):
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO comments (id_post, id_user, content)
            VALUES (%s, %s, %s)
        """, (post_id, user_id, comment))

        conn.commit()
        cursor.close()
        conn.close()

    # ----------------------------------------------------
    # GET COMMENTS
    # ----------------------------------------------------
    @staticmethod
    def get_comments(post_id):
        conn = get_db()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT 
                comments.content AS comment,
                comments.created_at,
                users.username,
                users.avatar_url
            FROM comments
            JOIN users ON comments.id_user = users.id_user
            WHERE comments.id_post=%s
            ORDER BY comments.created_at ASC
        """, (post_id,))

        comments = cursor.fetchall()

        cursor.close()
        conn.close()
        return comments

    # ----------------------------------------------------
    # GET COMMENT COUNT
    # ----------------------------------------------------
    @staticmethod
    def get_comment_count(post_id):
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT COUNT(*) FROM comments WHERE id_post=%s
        """, (post_id,))

        count = cursor.fetchone()[0]

        cursor.close()
        conn.close()
        return count

    # ----------------------------------------------------
    # SHARE POST
    # ----------------------------------------------------
    @staticmethod
    def share_post(user_id, original_post_id):
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT content, image_url
            FROM posts
            WHERE id_post=%s
        """, (original_post_id,))

        post = cursor.fetchone()

        if post:
            content, image_url = post
            new_content = f"🔁 Partagé : {content}"

            cursor.execute("""
                INSERT INTO posts (id_user, content, image_url)
                VALUES (%s, %s, %s)
            """, (user_id, new_content, image_url))

        conn.commit()
        cursor.close()
        conn.close()

    # ----------------------------------------------------
    # GET ALL POSTS + likes + comments
    # ----------------------------------------------------
    @staticmethod
    def get_all_posts():
        conn = get_db()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT 
                posts.id_post,
                posts.id_user,
                posts.content,
                posts.image_url,
                posts.created_at,
                users.username,
                users.avatar_url
            FROM posts
            JOIN users ON posts.id_user = users.id_user
            ORDER BY posts.created_at DESC
        """)

        posts = cursor.fetchall()
        cursor.close()
        conn.close()

        for p in posts:
            p["like_count"] = PostModel.get_like_count(p["id_post"])
            p["comment_count"] = PostModel.get_comment_count(p["id_post"])
            p["comments"] = PostModel.get_comments(p["id_post"])

        return posts
