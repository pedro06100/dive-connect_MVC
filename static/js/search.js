document.addEventListener("DOMContentLoaded", () => {
    const input = document.getElementById("userSearchInput");
    const resultsBox = document.getElementById("searchResults");

    if (!input) return;

    let timeout;

    input.addEventListener("input", () => {
        const q = input.value.trim();

        clearTimeout(timeout);

        if (q.length < 1) {
            resultsBox.style.display = "none";
            return;
        }

        timeout = setTimeout(() => {
            fetch(`/profile/search?q=${encodeURIComponent(q)}`)
                .then(res => res.json())
                .then(showResults);
        }, 250);
    });

    function showResults(list) {
        if (!list.length) {
            resultsBox.innerHTML = `<p style="padding:10px; color:#555;">Aucun utilisateur trouvé</p>`;
            resultsBox.style.display = "block";
            return;
        }

        resultsBox.innerHTML = list.map(user => `
            <div class="search-item" onclick="window.location.href='/profile/${user.id}'">
                <img src="${user.avatar_url || '/static/img/default_avatar.png'}" class="search-avatar">
                <span class="search-username">${user.username}</span>
            </div>
        `).join("");

        resultsBox.style.display = "block";
    }

    document.addEventListener("click", (e) => {
        if (!resultsBox.contains(e.target) && e.target !== input) {
            resultsBox.style.display = "none";
        }
    });
});
