function sendMessage() {


    let userInput = document.getElementById("userInput").value.toLowerCase().trim();

    let response = document.getElementById("response");

    if (userInput === "") {
        response.innerHTML = "Please enter your request.";
        return;
    }

    if (userInput.includes("appointment") || userInput.includes("book")) {

        response.innerHTML = "Opening appointment booking page...";
        setTimeout(() => {
            window.location.href = "/appointment";
        }, 1000);

    }

    else if (userInput.includes("doctor") || userInput.includes("specialist")) {

        response.innerHTML = "Showing available doctors...";
        setTimeout(() => {
            window.location.href = "/doctors";
        }, 1000);

    }

    else if (userInput.includes("report")) {

        response.innerHTML = "Opening your medical reports...";
        setTimeout(() => {
            window.location.href = "/medical-reports";
        }, 1000);

    }

    else if (userInput.includes("profile")) {

        response.innerHTML = "Opening your profile...";
        setTimeout(() => {
            window.location.href = "/profile";
        }, 1000);

    }

    else if (userInput.includes("history")) {

        response.innerHTML = "Opening your appointment history...";
        setTimeout(() => {
            window.location.href = "/appointment-history";
        }, 1000);

    }

    else {
        response.innerHTML = "Sorry, I didn't understand. Please try another command.";
    }
}
function startVoice() {

    const SpeechRecognition =
        window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        alert("Voice recognition is not supported in this browser.");
        return;
    }

    let recognition = new SpeechRecognition();

    recognition.lang = "en-US";
    recognition.continuous = false;
    recognition.interimResults = true;

    recognition.onstart = function() {
        document.getElementById("response").innerHTML =
            "Listening... Please speak now.";
    };

    recognition.onresult = function(event) {

        let spokenText = event.results[0][0].transcript;

        document.getElementById("userInput").value = spokenText;

        if (event.results[0].isFinal) {
            sendMessage();
        }
    };

    recognition.onerror = function(event) {

        document.getElementById("response").innerHTML =
            "Microphone error: " + event.error;
    };

    recognition.onend = function() {
        console.log("Voice recognition stopped.");
    };

    recognition.start();
}