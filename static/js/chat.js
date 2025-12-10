document.addEventListener("DOMContentLoaded", () => {

    const sendBtn = document.getElementById("chatSend");
    const input = document.getElementById("chatInput");
    const msgList = document.getElementById("chatMessages");
    const roomButtons = document.querySelectorAll(".room-btn");

    let currentRoom = "general";
    let ws = null;

    if (!sendBtn || !input || !msgList) {
        console.error("❌ Chat HTML non chargé → impossible d'initialiser le chat.");
        return;
    }

    // ==========================================
    // 🔌  Connexion WebSocket avec Room
    // ==========================================
    function connectToRoom(room) {

        // Si un WS existe déjà → on le ferme
        if (ws) {
            ws.close();
        }

        console.log(`🔄 Connexion à la room: ${room}`);

        ws = new WebSocket(`ws://127.0.0.1:5001/ws/chat/${room}`);

        ws.onopen = () => console.log(`🟢 WS CONNECTÉ (Room: ${room})`);
        ws.onerror = (err) => console.error("❌ WS ERROR:", err);
        ws.onclose = () => console.warn(`🔴 WS FERMÉ (Room: ${room})`);

        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);

            const div = document.createElement("div");
            div.className = "chat-msg-item";

            div.innerHTML = `
                <img src="${data.avatar}" class="avatar">
                <div class="content">
                    <div class="top">
                        <span class="username">${data.username}</span>
                        <span class="time">${data.time}</span>
                    </div>
                    <p class="text">${data.text}</p>
                </div>
            `;

            msgList.appendChild(div);
            msgList.scrollTop = msgList.scrollHeight;
        };
    }

    // ==========================================
    // 🚀  Charger l'historique d'une room
    // ==========================================
    function loadRoomHistory(room) {
        fetch(`/load_messages?room=${room}`)
            .then(res => res.json())
            .then(messages => {
                msgList.innerHTML = "";
                messages.forEach(m => {

                    const div = document.createElement("div");
                    div.className = "chat-msg-item";

                    div.innerHTML = `
                        <img src="${m.avatar_url}" class="avatar">
                        <div class="content">
                            <div class="top">
                                <span class="username">${m.username}</span>
                                <span class="time">${m.time}</span>
                            </div>
                            <p class="text">${m.text}</p>
                        </div>
                    `;

                    msgList.appendChild(div);
                });

                msgList.scrollTop = msgList.scrollHeight;
            });
    }

    // ==========================================
    // 🗂️  Changement de room
    // ==========================================
    roomButtons.forEach(btn => {
        btn.addEventListener("click", () => {

            // Visuel bouton
            roomButtons.forEach(b => b.classList.remove("active"));
            btn.classList.add("active");

            // Changement de room
            currentRoom = btn.dataset.room;

            // Charger historique
            loadRoomHistory(currentRoom);

            // Connecter WebSocket à la nouvelle room
            connectToRoom(currentRoom);
        });
    });

    // ==========================================
    // ✉️  Envoi d'un message à la room active
    // ==========================================
    sendBtn.addEventListener("click", () => {
        if (!ws || ws.readyState !== WebSocket.OPEN) {
            console.warn("⚠️ WebSocket non prêt.");
            return;
        }

        const text = input.value.trim();
        if (!text) return;

        ws.send(JSON.stringify({
            text: text,
            room: currentRoom,
            username: window.currentUsername || "Invité",
            avatar: window.currentAvatar || "/static/img/default_avatar.png"
        }));

        input.value = "";
    });

    // ==========================================
    // 🚀 Connexion automatique à la room par défaut
    // ==========================================
    loadRoomHistory(currentRoom);
    connectToRoom(currentRoom);
});
