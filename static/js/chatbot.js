// Format Gemini's answer into readable HTML
function formatMedicalAnswer(text) {

    const container = document.createElement("div");
    container.className = "formatted-medical-answer";

    // Separate headings even if Gemini returns them on the same line
    text = text.replace(
        /\s*(SHORT ANSWER:|KEY POINTS:|WHAT YOU CAN DO:|WHEN TO SEEK MEDICAL HELP:)/gi,
        "\n$1\n"
    );

    // Separate bullet points
    text = text.replace(/\s+•\s*/g, "\n• ");

    // Separate numbered points
    text = text.replace(/\s+(\d+\.)\s+/g, "\n$1 ");

    const lines = text.split("\n");

    lines.forEach(line => {

        line = line.trim();

        if (!line) return;

        // Section headings
        if (/^(SHORT ANSWER|KEY POINTS|WHAT YOU CAN DO|WHEN TO SEEK MEDICAL HELP):?$/i.test(line)) {

            const heading = document.createElement("h4");
            heading.textContent = line.replace(":", "");
            container.appendChild(heading);

        }

        // Bullet points
        else if (line.startsWith("•") || line.startsWith("- ") || line.startsWith("* ")) {

            let list = container.lastElementChild;

            if (!list || list.tagName !== "UL") {
                list = document.createElement("ul");
                container.appendChild(list);
            }

            const li = document.createElement("li");

            const content = line.replace(/^[•*-]\s*/, "");
            addFormattedText(li, content);

            list.appendChild(li);

        }

        // Numbered points
        else if (/^\d+\.\s/.test(line)) {

            let list = container.lastElementChild;

            if (!list || list.tagName !== "OL") {
                list = document.createElement("ol");
                container.appendChild(list);
            }

            const li = document.createElement("li");

            addFormattedText(li, line.replace(/^\d+\.\s*/, ""));

            list.appendChild(li);

        }

        // Normal paragraph
        else {

            const paragraph = document.createElement("p");

            addFormattedText(paragraph, line);

            container.appendChild(paragraph);

        }

    });

    return container;
}


// Format bold text safely
function addFormattedText(element, text) {

    const parts = text.split(/(\*\*.*?\*\*)/g);

    parts.forEach(part => {

        if (part.startsWith("**") && part.endsWith("**")) {

            const bold = document.createElement("strong");
            bold.textContent = part.slice(2, -2);

            element.appendChild(bold);

        } else {

            element.appendChild(document.createTextNode(part));

        }

    });

}


// Send patient message
async function sendChatMessage() {

    const input = document.getElementById("chatInput");
    const chatMessages = document.getElementById("chatMessages");

    const message = input.value.trim();

    if (!message) return;

    // Display patient message
    const userRow = document.createElement("div");
    userRow.className = "message-row user-row";

    const userDiv = document.createElement("div");
    userDiv.className = "user-message";
    userDiv.textContent = message;

    const userAvatar = document.createElement("div");
    userAvatar.className = "message-avatar user-avatar";
    userAvatar.textContent = "👤";

    userRow.appendChild(userDiv);
    userRow.appendChild(userAvatar);

    chatMessages.appendChild(userRow);

    input.value = "";
    input.disabled = true;

    // Loading message
    const loadingRow = document.createElement("div");
    loadingRow.className = "message-row bot-row";

    const loadingAvatar = document.createElement("div");
    loadingAvatar.className = "message-avatar";
    loadingAvatar.textContent = "✚";

    const loadingMessage = document.createElement("div");
    loadingMessage.className = "bot-message";
    loadingMessage.textContent = "Searching trusted medical information...";

    loadingRow.appendChild(loadingAvatar);
    loadingRow.appendChild(loadingMessage);

    chatMessages.appendChild(loadingRow);

    chatMessages.scrollTop = chatMessages.scrollHeight;

    try {

        const response = await fetch("/chatbot-message", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message
            })

        });

        const data = await response.json();

        // Remove loading message
        loadingRow.remove();

        const botRow = document.createElement("div");
        botRow.className = "message-row bot-row";

        const botAvatar = document.createElement("div");
        botAvatar.className = "message-avatar";
        botAvatar.textContent = "✚";

        const botContent = document.createElement("div");

        const botDiv = document.createElement("div");
        botDiv.className = "bot-message";

        if (data.reply) {

            botDiv.appendChild(formatMedicalAnswer(data.reply));

        } else {

            botDiv.textContent = "No response received.";

        }

        botContent.appendChild(botDiv);

        // Display medical references
        if (data.sources && data.sources.length > 0) {

            const sourceBox = document.createElement("div");
            sourceBox.className = "bot-message medical-reference-box";

            const heading = document.createElement("h4");
            heading.textContent = "Medical References";

            sourceBox.appendChild(heading);

            const sourceList = document.createElement("ul");

            data.sources.forEach(source => {

                try {

                    const url = new URL(source.url);

                    if (url.protocol !== "https:") return;

                    const li = document.createElement("li");

                    const link = document.createElement("a");

                    link.href = url.href;
                    link.textContent = source.title;
                    link.target = "_blank";
                    link.rel = "noopener noreferrer";

                    li.appendChild(link);
                    sourceList.appendChild(li);

                } catch (error) {

                    console.error("Invalid source URL:", error);

                }

            });

            if (sourceList.children.length > 0) {

                sourceBox.appendChild(sourceList);
                botContent.appendChild(sourceBox);

            }

        }

        botRow.appendChild(botAvatar);
        botRow.appendChild(botContent);

        chatMessages.appendChild(botRow);

        if (!response.ok) {
            console.error("Chatbot request failed:", data.reply);
        }

    } catch (error) {

        loadingRow.remove();

        const errorRow = document.createElement("div");
        errorRow.className = "message-row bot-row";

        const errorDiv = document.createElement("div");
        errorDiv.className = "bot-message";

        errorDiv.textContent =
            "Something went wrong. Please try again.";

        errorRow.appendChild(errorDiv);

        chatMessages.appendChild(errorRow);

        console.error("Chatbot error:", error);

    } finally {

        input.disabled = false;
        input.focus();

        chatMessages.scrollTop = chatMessages.scrollHeight;

    }

}