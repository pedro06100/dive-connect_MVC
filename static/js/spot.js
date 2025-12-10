document.addEventListener("DOMContentLoaded", () => {
    console.log("INIT GLOBE JS");

    const container = document.getElementById("globe-container");
    if (!container) {
        console.error("❌ globe-container introuvable !");
        return;
    }

    // ==============================
    // VARIABLES GLOBALES
    // ==============================
    let renderer, scene, camera, controls, globe;
    let autoRotate = true;   

    // ==============================
    // THREE.JS INITIALISATION
    // ==============================
    renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(container.clientWidth, container.clientHeight);
    renderer.setPixelRatio(window.devicePixelRatio);
    container.appendChild(renderer.domElement);

    scene = new THREE.Scene();
    scene.background = new THREE.Color(0x00111a);

    camera = new THREE.PerspectiveCamera(
        45,
        container.clientWidth / container.clientHeight,
        0.1,
        1000
    );
    camera.position.set(0, 0, 250);

    controls = new THREE.OrbitControls(camera, renderer.domElement);
    controls.enableZoom = true;
    controls.enableRotate = true;
    controls.enablePan = false;
    controls.minDistance = 140;
    controls.maxDistance = 380;
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;

    scene.add(new THREE.AmbientLight(0xffffff, 1));

    // ==============================
    // GLOBE
    // ==============================
    globe = new ThreeGlobe()
        .globeImageUrl("https://unpkg.com/three-globe/example/img/earth-blue-marble.jpg")
        .bumpImageUrl("https://unpkg.com/three-globe/example/img/earth-topology.png");

    scene.add(globe);

    // ==============================
    // SPOTS
    // ==============================
    const SPOTS = [
        {
            lat: -8.4095,
            lng: 115.1889,
            name: "Tulamben – USS Liberty",
            img: "static/uploads/spots/USAT-Liberty-Wreck-In-Tulamben.png",
            description: "L’USAT Liberty est un cargo de l’United States Army construit en 1918. Navire de classe 1037, sa construction est commandée par l’United States Shipping Board dans le cadre de la Première Guerre mondiale. C’est le premier navire construit par la Federal Shipbuilding and Drydock Company à Kerney dans le New Jersey."
        },
        {
            lat: -8.7289,
            lng: 115.5443,
            name: "Nusa Penida – Manta Point",
            img: "static/uploads/spots/Manta-Point-Nusa-Penida.webp",
            description: "Manta Point est situé dans une petite baie fermée par une île. C'est la station de nettoyage favorite des Raies Manta de 3-5 mètres de la région. Celle-ci se situe sur un gros rocher de 10 mètres de diamètre par 7 mètres de hauteur, auprès duquel de nombreux poissons nettoyeurs attendent nos géants des mers. La station de nettoyage se situe un peu à l’Ouest de la baie, proche de son centre. Quand les plongeurs sont nombreux, il est parfois préférable de s’éloigner de cette station de nettoyage pour observer ces animaux géant sur les bordures de la baie ou en pleine eau. "
        },
        {
            lat: -7.9480,
            lng: 112.651,
            name: "Amed – Coral Garden",
            img: "static/uploads/spots/Amed-Dive-Center-Hotel-Uyah-Amedspa-resort-amed-bali-accommodation-and-diving-pacakges-1a-2-1024x683.webp",
            description: " Site peu profond situé dans une des régions les plus riches et biodiverses de Tulamben. C’est aussi le site où l’on voit le plus souvent des requins à pointes noires. Ce magnifique récif de corail abrite aussi de nombreuses variétés de poissons clown cachés dans les anémones (blanches, vertes et bleues), accessible aux plongeurs de tout niveaux. Ce spot est aussi idéal pour la photographie sous-marine. Le jardin de corail est un site idéal pour les plongeurs débutants et expérimentés. Il offre une opportunité unique de comparer le corail naturel avec celui du récif artificiel présent sur le site, regorgeant lui aussi de poissons rares et de coraux. A seulement 30 mètres du bord, trois poissons feuilles sont résidants du récif artificiel. "
        }
    ];

    globe
        .pointsData(SPOTS)
        .pointLat(d => d.lat)
        .pointLng(d => d.lng)
        .pointColor(() => "rgba(0,220,255,1)")
        .pointAltitude(0.06)
        .pointRadius(1.6)
        .pointResolution(16);

    // ==============================
    // POPUP ELEMENTS
    // ==============================
    const modal = document.getElementById("spotModal");
    const closeModal = document.getElementById("closeModal");
    const modalTitle = document.getElementById("modalTitle");
    const modalImage = document.getElementById("modalImage");
    const modalDescription = document.getElementById("modalDescription");

    const raycaster = new THREE.Raycaster();
    const mouse = new THREE.Vector2();

    // ==============================
    // CLICK = STOP ROTATION + CHECK POINT
    // ==============================
    renderer.domElement.addEventListener("click", (event) => {
        autoRotate = false; 

        const rect = renderer.domElement.getBoundingClientRect();

        mouse.x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
        mouse.y = -((event.clientY - rect.top) / rect.height) * 2 + 1;

        raycaster.setFromCamera(mouse, camera);

        const intersects = raycaster.intersectObjects(scene.children, true);

        if (intersects.length > 0) {
            const obj = intersects[0].object;

            if (obj.__data) {
                const spot = obj.__data;

                modalTitle.textContent = spot.name;
                modalImage.src = spot.img;
                modalDescription.textContent = spot.description;

                modal.classList.remove("hidden");
                modal.style.display = "flex";
            }
        }
    });

    // ==============================
    // FERMETURE POPUP
    // ==============================
    closeModal.onclick = () => {
        modal.classList.add("hidden");
        autoRotate = true;
    };

    modal.onclick = (e) => {
        if (e.target === modal) {
            modal.classList.add("hidden");
            autoRotate = true;
        }
    };

    // ==============================
    // ANIMATION LOOP
    // ==============================
    function animate() {
        requestAnimationFrame(animate);

        controls.update();

        if (autoRotate) {
            globe.rotation.y += 0.001;
        }

        renderer.render(scene, camera);
    }

    animate();

    console.log("🌎 Globe + Spots + Popup READY");
});
