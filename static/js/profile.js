document.addEventListener("DOMContentLoaded", () => {

    console.log("JS profile chargé !");

    /* ========================= COVER EDIT ========================= */

    const editBtn = document.getElementById("editCoverBtn");
    const modal = document.getElementById("coverModal");
    const closeModal = document.getElementById("closeCoverModal");
    const inputFile = document.getElementById("coverInput");
    const preview = document.getElementById("coverPreview");
    const saveBtn = document.getElementById("saveCoverBtn");

    if (!editBtn || !modal) {
        console.error("⚠ Impossible de trouver les éléments cover");
        return;
    }

    let selectedFile = null;

    editBtn.addEventListener("click", () => {
        modal.classList.remove("hidden");
    });

    closeModal.addEventListener("click", () => {
        modal.classList.add("hidden");
    });

    inputFile.addEventListener("change", (e) => {
        selectedFile = e.target.files[0];
        if (selectedFile) {
            preview.src = URL.createObjectURL(selectedFile);
        }
    });

    saveBtn.addEventListener("click", async () => {
        if (!selectedFile) return alert("Veuillez choisir une image");

        const formData = new FormData();
        formData.append("cover_photo", selectedFile);

        const response = await fetch("/profile/update_cover", {
            method: "POST",
            body: formData
        });

        const result = await response.json();

        if (result.success) {
            modal.classList.add("hidden");
            document.querySelector(".cover-img").src = result.new_cover_url;
        } else {
            alert("Erreur : " + result.message);
        }
    });

    /* ========================= AVATAR EDIT ========================= */

    const editAvatarBtn = document.getElementById("editAvatarBtn");
    const avatarModal = document.getElementById("avatarModal");
    const closeAvatarModal = document.getElementById("closeAvatarModal");
    const avatarInput = document.getElementById("avatarInput");
    const avatarPreview = document.getElementById("avatarPreview");
    const saveAvatarBtn = document.getElementById("saveAvatarBtn");

    let selectedAvatar = null;

    editAvatarBtn.addEventListener("click", () => {
        avatarModal.classList.remove("hidden");
    });

    closeAvatarModal.addEventListener("click", () => {
        avatarModal.classList.add("hidden");
    });

    avatarInput.addEventListener("change", (e) => {
        selectedAvatar = e.target.files[0];
        if (selectedAvatar) {
            avatarPreview.src = URL.createObjectURL(selectedAvatar);
        }
    });

    saveAvatarBtn.addEventListener("click", async () => {
        if (!selectedAvatar) {
            alert("Veuillez choisir une image");
            return;
        }

        const formData = new FormData();
        formData.append("avatar_photo", selectedAvatar);

        const response = await fetch("/profile/update_avatar", {
            method: "POST",
            body: formData
        });

        const result = await response.json();

        if (result.success) {
            avatarModal.classList.add("hidden");
            document.querySelector(".profile-avatar").src = result.new_avatar_url;
        } else {
            alert("Erreur : " + result.message);
        }
    });

});
