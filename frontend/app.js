const API = "http://127.0.0.1:5000";

// ---------- AUTH ----------
function register() {
    fetch(API + "/register", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
            username: document.getElementById("username").value,
            password: document.getElementById("password").value
        })
    }).then(() => {
        alert("Registered!");
        window.location.href = "index.html";
    });
}

function login() {
    fetch(API + "/login", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        credentials: "include",
        body: JSON.stringify({
            username: document.getElementById("username").value,
            password: document.getElementById("password").value
        })
    })
    .then(res => {
        if (res.ok) {
            window.location.href = "dashboard.html";
        } else {
            alert("Login failed");
        }
    });
}

function logout() {
    fetch(API + "/logout", {
        credentials: "include"
    }).then(() => location.href = "index.html");
}

// ---------- ADD CARD ----------
function addCard() {
    let formData = new FormData();
    formData.append("name", document.getElementById("name").value);
    formData.append("type", document.getElementById("type").value);
    formData.append("image", document.getElementById("image").files[0]);

    fetch(API + "/add-card", {
        method: "POST",
        body: formData,
        credentials: "include"
    }).then(() => {
        loadCards();
    });
}

// ---------- LOAD CARDS ----------
function loadCards() {
    fetch(API + "/cards", {
        credentials: "include"
    })
    .then(res => res.json())
    .then(cards => {

        let list = document.getElementById("cardList");
        list.innerHTML = "";

        let counts = {};

        cards.forEach(card => {

            // count for chart
            counts[card.type] = (counts[card.type] || 0) + 1;

            // create card UI
            let div = document.createElement("div");

            div.innerHTML = `
                <strong>${card.name}</strong> (${card.type})<br>
                ${card.image ? `<img src="http://127.0.0.1:5000/uploads/${card.image}" width="100">` : ""}
                <hr>
            `;

            list.appendChild(div);
        });

        renderChart(counts);
    });
}

// ---------- CHART ----------
function renderChart(counts) {
    new Chart(document.getElementById("chart"), {
        type: "bar",
        data: {
            labels: Object.keys(counts),
            datasets: [{
                label: "Cards by Type",
                data: Object.values(counts)
            }]
        }
    });
}

// auto-load dashboard
if (window.location.pathname.includes("dashboard")) {
    loadCards();
}
