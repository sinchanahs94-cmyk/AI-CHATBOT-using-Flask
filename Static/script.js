function addMessage(sender, message) {
    let chatBox = document.getElementById("chat-box");

    let msg = document.createElement("div");

    if (sender === "user") {
        msg.className = "user-msg";
        msg.innerHTML = "🧑 " + message;
    } else {
        msg.className = "bot-msg";
        msg.innerHTML = "🤖 " + message;
    }

    chatBox.appendChild(msg);
    chatBox.scrollTop = chatBox.scrollHeight;
}

function sendMessage() {
    let input = document.getElementById("user-input");
    let message = input.value;

    if (!message) return;

    addMessage("user", message);
    input.value = "";

    fetch("/chat", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ message: message })
    })
    .then(res => res.json())
    .then(data => {
        addMessage("bot", data.reply);
    })
    .catch(err => {
        console.log("Error:", err);
        addMessage("bot", "Server error ❌");
    });

    input.focus();
}

function clearChat() {
    document.getElementById("chat-box").innerHTML = "";
}

function startVoice() {
    let recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
    recognition.lang = "en-US";

    recognition.start();

    recognition.onresult = function(event) {
        document.getElementById("user-input").value =
            event.results[0][0].transcript;
    };
}