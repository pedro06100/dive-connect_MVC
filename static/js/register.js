document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("registerForm");
    const genderBtns = document.querySelectorAll(".gender-btn");
    const genderInput = document.getElementById("gender");

    /* ------------------------------- */
    /* Choix du genre (toggle bouton) */
    /* ------------------------------- */
    genderBtns.forEach(btn => {
        btn.addEventListener("click", () => {
            genderBtns.forEach(b => b.classList.remove("active"));
            btn.classList.add("active");
            genderInput.value = btn.dataset.value;
        });
    });

    /* ------------------------------- */
    /* Soumission du formulaire        */
    /* ------------------------------- */
    form.addEventListener("submit", async (e) => {
        e.preventDefault();

        const data = new FormData();
        
        const firstname = document.getElementById("firstname").value;
        const lastname = document.getElementById("lastname").value;

        // username fusionné (format : prénom.nom)
        const username = `${firstname}.${lastname}`.toLowerCase();

        data.append("username", username);
        data.append("email", document.getElementById("email").value);
        data.append("password", document.getElementById("password").value);
        data.append("birthdate", document.getElementById("birthdate").value);
        data.append("bio", "");
        data.append("gender", genderInput.value);
        data.append("divelevel", document.getElementById("divelevel").value);
        data.append("dive_level", document.getElementById("dive_level").value);

        const fileInput = document.getElementById("avatar");
        if (fileInput && fileInput.files.length > 0) {
            data.append("avatar", fileInput.files[0]);
        }

        try {
            const res = await fetch("/register", {
                method: "POST",
                body: data,
            });

            const json = await res.json();

            if (json.success) {
                window.location.href = "/feed";
            } else {
                alert(json.message);
            }

        } catch (err) {
            console.error(err);
            alert("Erreur serveur");
        }
    });
});
