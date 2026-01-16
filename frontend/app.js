const API_URL = "http://localhost:8000";
const chatBox = document.getElementById("chatBox");
const userInput = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");
const generateBtn = document.getElementById("generateBtn");
const settingsBtn = document.getElementById("settingsBtn");
const closeSettingsBtn = document.getElementById("closeSettings");
const settingsOverlay = document.getElementById("settingsOverlay");
const pipelineFloat = document.getElementById("pipelineFloat");
const pipelineStage = document.getElementById("pipelineStage");
const pipelineIteration = document.getElementById("pipelineIteration");

// Load settings on page load
function loadSettings() {
    document.getElementById("authorName").value = localStorage.getItem("authorName") || "";
    document.getElementById("authorBackground").value = localStorage.getItem("authorBackground") || "";
    document.getElementById("personalContext").value = localStorage.getItem("personalContext") || "";
    document.getElementById("minScore").value = localStorage.getItem("minScore") || "75";
    document.getElementById("maxIterations").value = localStorage.getItem("maxIterations") || "3";
}

// Save settings to localStorage
function saveSettings() {
    localStorage.setItem("authorName", document.getElementById("authorName").value);
    localStorage.setItem("authorBackground", document.getElementById("authorBackground").value);
    localStorage.setItem("personalContext", document.getElementById("personalContext").value);
    localStorage.setItem("minScore", document.getElementById("minScore").value);
    localStorage.setItem("maxIterations", document.getElementById("maxIterations").value);
}

// Settings modal controls
settingsBtn.addEventListener("click", () => {
    settingsOverlay.classList.add("active");
});

closeSettingsBtn.addEventListener("click", closeSettings);

function closeSettings() {
    settingsOverlay.classList.remove("active");
}

settingsOverlay.addEventListener("click", (e) => {
    if (e.target === settingsOverlay) {
        closeSettings();
    }
});

// Pipeline visualization
function showPipeline() {
    pipelineFloat.style.display = "block";
}

function hidePipeline() {
    pipelineFloat.style.display = "none";
}

function updatePipeline(stage, iteration, maxIterations) {
    pipelineStage.textContent = stage;
    pipelineIteration.textContent = `Iteration ${iteration}/${maxIterations}`;
}

// Generate LinkedIn post
async function generatePost() {
    const topic = userInput.value.trim();
    if (!topic) {
        userInput.focus();
        return;
    }

    // Clear welcome message
    const welcome = chatBox.querySelector(".welcome");
    if (welcome) welcome.remove();

    // Save settings
    saveSettings();

    // Add user message
    addMessage(`Generate post about: ${topic}`, "user");
    userInput.value = "";
    autoResizeTextarea();

    // Show pipeline
    const maxIter = parseInt(document.getElementById("maxIterations").value);
    let currentIteration = 1;
    updatePipeline("Writer", currentIteration, maxIter);
    showPipeline();

    // Disable buttons
    sendBtn.disabled = true;
    generateBtn.disabled = true;

    // Animate pipeline steps
    const steps = ["Writer", "Critic", "Editor"];
    let stepIndex = 0;
    const pipelineInterval = setInterval(() => {
        stepIndex = (stepIndex + 1) % 3;
        if (stepIndex === 0) {
            currentIteration = Math.min(currentIteration + 1, maxIter);
        }
        updatePipeline(steps[stepIndex], currentIteration, maxIter);
    }, 2000);

    try {
        const response = await fetch(`${API_URL}/generate-post`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                topic: topic,
                author_name: document.getElementById("authorName").value,
                author_background: document.getElementById("authorBackground").value,
                personal_context: document.getElementById("personalContext").value,
                min_score: parseInt(document.getElementById("minScore").value),
                max_iterations: maxIter
            })
        });

        clearInterval(pipelineInterval);

        if (!response.ok) {
            throw new Error(`Server error: ${response.status}`);
        }

        const data = await response.json();

        if (data.error) {
            addMessage(`Error: ${data.error}`, "agent");
        } else {
            const resultText = `**Quality Score: ${data.final_score}/100** (${data.iterations.length} iterations, ${data.passed ? "✓ passed" : "✗ did not pass"})\n\n${data.final_post}`;
            addMessage(resultText, "agent");
        }

    } catch (error) {
        clearInterval(pipelineInterval);
        addMessage(`Error: Could not reach the server. ${error.message}`, "agent");
    }

    // Reset UI
    hidePipeline();
    sendBtn.disabled = false;
    generateBtn.disabled = false;
    chatBox.scrollTop = chatBox.scrollHeight;
}

// Set query from example buttons
function setQuery(text) {
    userInput.value = text;
    userInput.focus();
}

// Send chat message
async function sendMessage() {
    const message = userInput.value.trim();
    if (!message) {
        userInput.focus();
        return;
    }

    // Clear welcome message
    const welcome = chatBox.querySelector(".welcome");
    if (welcome) welcome.remove();

    // Add user message
    addMessage(message, "user");
    userInput.value = "";
    autoResizeTextarea();

    // Disable buttons
    sendBtn.disabled = true;
    generateBtn.disabled = true;

    try {
        const response = await fetch(`${API_URL}/chat`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message })
        });

        if (!response.ok) {
            throw new Error(`Server error: ${response.status}`);
        }

        const data = await response.json();

        // Show tool trace if tools were used
        if (data.tools_used && data.tools_used.length > 0) {
            const traceDiv = document.createElement("div");
            traceDiv.className = "tool-trace";
            traceDiv.innerHTML = `<strong>Tools Used:</strong> ${data.tools_used.map(t => `${t.tool}(${JSON.stringify(t.input)})`).join(", ")}`;
            chatBox.appendChild(traceDiv);
        }

        // Add agent response
        addMessage(data.response, "agent");

    } catch (error) {
        addMessage(`Error: Could not reach the agent. ${error.message}`, "agent");
    }

    // Reset buttons
    sendBtn.disabled = false;
    generateBtn.disabled = false;
    chatBox.scrollTop = chatBox.scrollHeight;
}

// Add message to chat
function addMessage(text, type) {
    const messageDiv = document.createElement("div");
    messageDiv.className = `message ${type}`;

    const label = document.createElement("div");
    label.className = "label";
    label.textContent = type === "user" ? "You" : "Agent";

    const content = document.createElement("div");
    content.className = "content";

    if (type === "agent") {
        content.innerHTML = marked.parse(text);
    } else {
        content.textContent = text;
    }

    messageDiv.appendChild(label);
    messageDiv.appendChild(content);
    chatBox.appendChild(messageDiv);
    chatBox.scrollTop = chatBox.scrollHeight;
}

// Auto-resize textarea
function autoResizeTextarea() {
    userInput.style.height = 'auto';
    userInput.style.height = Math.min(userInput.scrollHeight, 200) + 'px';
}

userInput.addEventListener('input', autoResizeTextarea);

// Enter key to send (Shift+Enter for new line)
userInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

// Load settings on page load
document.addEventListener("DOMContentLoaded", loadSettings);