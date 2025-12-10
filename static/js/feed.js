// ======================================================
// PREVIEW IMAGE POUR CREATION POST
// ======================================================
const postImage = document.getElementById("postImage");
const previewImage = document.getElementById("previewImage");

if (postImage) {
    postImage.addEventListener("change", () => {
        const file = postImage.files[0];
        if (file) {
            previewImage.src = URL.createObjectURL(file);
            previewImage.classList.remove("hidden");
        }
    });
}


// ======================================================
// CREATION DE POST
// ======================================================
document.getElementById("publishPost")?.addEventListener("click", async () => {
    const content = document.getElementById("postText").value.trim();
    const imageFile = document.getElementById("postImage").files[0];

    const formData = new FormData();
    formData.append("content", content);
    if (imageFile) formData.append("image", imageFile);

    const res = await fetch("/create_post", {
        method: "POST",
        body: formData
    });

    const data = await res.json();

    if (data.success) {
        location.reload(); // recharge le feed
    }
});


// ======================================================
// LIKE / UNLIKE
// ======================================================
document.querySelectorAll(".like-btn").forEach(btn => {
    btn.addEventListener("click", async () => {
        const postId = btn.dataset.post;

        const res = await fetch("/toggle_like", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ post_id: postId })
        });

        const data = await res.json();

        if (data.success) {
            const likeCount = btn.nextElementSibling;
            let count = parseInt(likeCount.textContent);

            if (data.liked) {
                count += 1;
                btn.classList.add("liked");
            } else {
                count -= 1;
                btn.classList.remove("liked");
            }
            likeCount.textContent = count;
        }
    });
});


// ======================================================
// AFFICHER / CACHER LA ZONE DE COMMENTAIRES
// ======================================================
document.querySelectorAll(".comment-btn").forEach(btn => {
    btn.addEventListener("click", () => {
        const postId = btn.dataset.post;
        const box = document.getElementById(`comments-${postId}`);
        box.classList.toggle("hidden");
    });
});


// ======================================================
// ENVOYER UN COMMENTAIRE
// ======================================================
document.querySelectorAll(".submit-comment").forEach(btn => {
    btn.addEventListener("click", async () => {
        const postId = btn.dataset.post;
        const textarea = document.querySelector(`.comment-input[data-post="${postId}"]`);
        const comment = textarea.value.trim();

        if (!comment) return;

        const formData = new FormData();
        formData.append("post_id", postId);
        formData.append("comment", comment);

        const res = await fetch("/add_comment", {
            method: "POST",
            body: formData
        });

        const data = await res.json();

        if (data.success) {
            location.reload(); // recharge les commentaires
        }
    });
});


// ======================================================
// PARTAGE DE POST
// ======================================================
document.querySelectorAll(".share-btn").forEach(btn => {
    btn.addEventListener("click", async () => {
        const postId = btn.dataset.post;

        const res = await fetch("/share_post", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ post_id: postId })
        });

        const data = await res.json();

        if (data.success) {
            alert("Post partagé !");
            location.reload();
        }
    });
});


// ======================================================
// LOGOUT
// ======================================================
document.getElementById("logoutBtn")?.addEventListener("click", () => {
    window.location.href = "/logout";
});
