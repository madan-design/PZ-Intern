// ---------------- DEV MODE ----------------
const DEV_MODE = true; // set false in production

const debugPanel = document.getElementById("debugPanel");
const debugOutput = document.getElementById("debugOutput");

function logDebug(data) {
    if (!DEV_MODE) return;
    debugPanel.classList.remove("hidden");

    debugOutput.textContent += "\n\n" + JSON.stringify(data, null, 2);
    debugPanel.scrollTop = debugPanel.scrollHeight;
}

// ---------------- MAIN ELEMENTS ----------------
const input = document.getElementById("chatInput");
const sendBtn = document.getElementById("sendBtn");
const chatWindow = document.getElementById("chatWindow");
const logoutBtn = document.getElementById("logoutBtn");

// --------------- Force Login ----------------
if (!localStorage.getItem("token")) {
    window.location.href = "login.html";
}

// --------------- Add Chat Message ------------
function addMessage(text, isUser = false) {
    const msg = document.createElement("div");
    msg.className = "msg " + (isUser ? "user-msg" : "bot-msg");
    msg.textContent = text;
    chatWindow.appendChild(msg);
    chatWindow.scrollTop = chatWindow.scrollHeight;
}

// --------------- Typing Animation -------------
function showTyping() {
    const box = document.createElement("div");
    box.className = "typing";
    box.id = "typing";
    box.innerHTML = "<span></span><span></span><span></span>";
    chatWindow.appendChild(box);
    chatWindow.scrollTop = chatWindow.scrollHeight;
}

function hideTyping() {
    const t = document.getElementById("typing");
    if (t) t.remove();
}

// --------------- SEND QUERY -------------------
async function sendQuery() {
    let text = input.value.trim();
    if (text === "") return;

    addMessage(text, true);
    input.value = "";
    input.disabled = true;
    sendBtn.disabled = true;

    showTyping();

    try {
        const res = await fetch("http://127.0.0.1:8000/ems/query", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                Authorization: "Bearer " + localStorage.getItem("token"),
            },
            body: JSON.stringify({ query: text }),
        });

        const data = await res.json();
        hideTyping();

        // ---------------- DEV LOGGING ----------------
        logDebug({
            user_query: text,
            sql_used: data.sql_used || data.sql || "N/A",
            filters: data.filters || "N/A",
            db_result: data.db_result || data.result || "N/A",
            nlp_answer: data.nlp_answer || data.nlp || "N/A"
        });

        // ---------------- BOT REPLY ----------------
        const botReply =
            data.nlp_answer ||
            data.nlp ||
            data.message ||
            "⚠ No response";

        addMessage(botReply, false);

    } catch (err) {
        hideTyping();
        addMessage("⚠ Server error.", false);
        logDebug({ error: err.toString() });
    }

    input.disabled = false;
    sendBtn.disabled = false;
    input.focus();
}

// ENTER key
input.addEventListener("keypress", (e) => {
    if (e.key === "Enter") {
        e.preventDefault();
        sendQuery();
    }
});

// SEND button
sendBtn.onclick = sendQuery;

// LOGOUT
logoutBtn.onclick = () => {
    localStorage.removeItem("token");
    window.location.href = "login.html";
};
