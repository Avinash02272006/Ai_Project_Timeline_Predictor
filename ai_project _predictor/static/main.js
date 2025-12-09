document.addEventListener("DOMContentLoaded", () => {
    const chatContainer = document.getElementById("chat-container");
    const userInput = document.getElementById("user-input");
    const sendBtn = document.getElementById("send-btn");
    const userId = "user_" + Date.now(); // simple session

    async function sendMessage() {
        const message = userInput.value.trim();
        if (!message) return;

        // Display user message
        const userDiv = document.createElement("div");
        userDiv.className = "user-message";
        userDiv.innerHTML = `<div class="markdown-content">${marked.parse(message)}</div>`;
        chatContainer.appendChild(userDiv);
        chatContainer.scrollTop = chatContainer.scrollHeight;
        userInput.value = "";

        // Display bot typing
        const botDiv = document.createElement("div");
        botDiv.className = "bot-message";
        botDiv.innerHTML = `<div class="markdown-content">AI is typing...</div>`;
        chatContainer.appendChild(botDiv);
        chatContainer.scrollTop = chatContainer.scrollHeight;

        try {
            const response = await fetch("/chat", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({message, user_id: userId})
            });
            const data = await response.json();

            // Update bot reply
            botDiv.innerHTML = `<div class="markdown-content">${marked.parse(data.reply)}</div>`;

            // Render charts
            if (data.chart_data && Object.keys(data.chart_data).length > 0) {
                const chartWrapper = document.createElement("div");
                chartWrapper.className = "chart-wrapper";

                // Pie chart for cost
                const costCanvas = document.createElement("canvas");
                chartWrapper.appendChild(costCanvas);
                new Chart(costCanvas, {
                    type: "doughnut",
                    data: {
                        labels: data.chart_data.cost_labels,
                        datasets: [{
                            label: "Cost (INR)",
                            data: data.chart_data.cost_values,
                            backgroundColor: ["#3b82f6","#f59e0b","#10b981","#ef4444"]
                        }]
                    },
                    options: { plugins: { legend: { position: "bottom" }, title: { display: true, text: "Cost Distribution" } } }
                });

                // Bar chart for timeline
                const timeCanvas = document.createElement("canvas");
                chartWrapper.appendChild(timeCanvas);
                new Chart(timeCanvas, {
                    type: "bar",
                    data: {
                        labels: data.chart_data.time_labels,
                        datasets: [{
                            label: "Timeline (weeks)",
                            data: data.chart_data.time_values,
                            backgroundColor: ["#6366f1","#f43f5e","#f97316","#14b8a6"]
                        }]
                    },
                    options: { indexAxis: 'y', plugins: { legend: { display: false }, title: { display: true, text: "Timeline Breakdown" } }, scales: { x: { beginAtZero: true } } }
                });

                botDiv.appendChild(chartWrapper);
                chatContainer.scrollTop = chatContainer.scrollHeight;
            }

        } catch (err) {
            botDiv.innerHTML = `<div class="markdown-content">⚠️ Unable to reach server. Try again.</div>`;
            console.error(err);
        }
    }

    sendBtn.addEventListener("click", sendMessage);
    userInput.addEventListener("keydown", (e) => { if(e.key==="Enter"){e.preventDefault(); sendMessage();} });
});
