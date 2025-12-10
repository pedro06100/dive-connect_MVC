document.getElementById('loginForm').addEventListener('submit', async (e) => {
  e.preventDefault();

  const email = document.getElementById('email').value.trim();
  const password = document.getElementById('password').value.trim();

  try {

    const response = await fetch("/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password })
    });

    // ---------- Vérification HTTP ----------
    if (!response.ok) {
      const errorText = await response.text();
      console.error("Réponse serveur :", errorText);
      alert("Erreur côté serveur (HTTP " + response.status + ")");
      return;
    }

    const data = await response.json();

    // ---------- Connexion réussie ----------
    if (data.success) {

      localStorage.setItem("user_id", data.user_id);
      localStorage.setItem("username", data.username);
      localStorage.setItem("email", data.email || email); // fallback de sécurité

      window.location.href = "/feed";
      return;
    }

    // ---------- Identifiants incorrects ----------
    alert(data.message || "Identifiants incorrects");

  } catch (error) {
    console.error("Erreur JS :", error);
    alert("Erreur : impossible de contacter le serveur.");
  }
});
