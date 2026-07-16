// ==========================
// Dashboard Charts
// ==========================

const energyChart = document.getElementById("energyChart");

if (energyChart) {
    const labels = window.dashboardData?.monthly_labels || ["Jan", "Feb", "Mar", "Apr", "May", "Jun"];
    const values = window.dashboardData?.monthly_values || [42000, 45500, 43800, 49000, 51200, 52450];

    new Chart(energyChart, {
        type: "line",
        data: {
            labels: labels,
            datasets: [{
                label: "Energy Consumption (kWh)",
                data: values,
                borderWidth: 3,
                tension: 0.4,
                fill: true
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
}

const departmentChart = document.getElementById("departmentChart");

if (departmentChart) {
    const labels = window.dashboardData?.department_labels || ["CS", "Library", "Hostel", "Admin", "Lab"];
    const values = window.dashboardData?.department_values || [8200, 4200, 7600, 3100, 6800];

    new Chart(departmentChart, {
        type: "bar",
        data: {
            labels: labels,
            datasets: [{
                label: "Energy Usage",
                data: values,
                borderWidth: 1,
                borderRadius: 12
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
}


// ==========================
// Prediction Page ML API
// ==========================

const predictionForm = document.getElementById("predictionForm");

if (predictionForm) {
    predictionForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const month = document.getElementById("month").value;
        const department = document.getElementById("department").value;
        const occupancy = document.getElementById("occupancy").value;
        const workingDays = document.getElementById("workingDays").value;
        const previousUsage = document.getElementById("previousUsage").value;

        try {
            const response = await fetch("/predict", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    month,
                    department,
                    occupancy,
                    workingDays,
                    previousUsage
                })
            });

            const result = await response.json();

            if (!result.success) {
                alert("Prediction failed: " + result.error);
                return;
            }

            document.getElementById("emptyState").classList.add("hidden");
            document.getElementById("resultContent").classList.remove("hidden");

            document.getElementById("predictedEnergy").textContent =
                `${Number(result.predicted_energy).toLocaleString()} kWh`;

            document.getElementById("carbonEmission").textContent =
                `${Number(result.carbon_emission).toLocaleString()} kg CO₂`;

            document.getElementById("usageStatus").textContent = result.status;
            document.getElementById("recommendationText").textContent = result.recommendation;

        } catch (error) {
            alert("Something went wrong while connecting to the ML model.");
            console.error(error);
        }
    });
}


// ==========================
// Auto Working Days
// ==========================

const monthInput = document.getElementById("month");
const workingDaysInput = document.getElementById("workingDays");

if (monthInput && workingDaysInput) {
    const workingDaysMap = {
        January: 22,
        February: 20,
        March: 23,
        April: 22,
        May: 23,
        June: 22,
        July: 23,
        August: 22,
        September: 21,
        October: 23,
        November: 21,
        December: 20
    };

    monthInput.addEventListener("change", function () {
        const selectedMonth = monthInput.value;

        if (workingDaysMap[selectedMonth]) {
            workingDaysInput.value = workingDaysMap[selectedMonth];
        }
    });
}


// ==========================
// Analytics Charts
// ==========================

const analyticsDepartmentChart = document.getElementById("analyticsDepartmentChart");

if (analyticsDepartmentChart) {
    const labels = window.analyticsData?.department_labels || [];
    const values = window.analyticsData?.department_values || [];

    new Chart(analyticsDepartmentChart, {
        type: "bar",
        data: {
            labels: labels,
            datasets: [{
                label: "Energy Usage",
                data: values,
                borderWidth: 1,
                borderRadius: 12
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
}

const carbonChart = document.getElementById("carbonChart");

if (carbonChart) {
    const labels = window.analyticsData?.carbon_labels || [];
    const values = window.analyticsData?.carbon_values || [];

    new Chart(carbonChart, {
        type: "doughnut",
        data: {
            labels: labels,
            datasets: [{
                data: values,
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: "bottom"
                }
            }
        }
    });
}

const occupancyChart = document.getElementById("occupancyChart");

if (occupancyChart) {
    const points = window.analyticsData?.occupancy_points || [];

    new Chart(occupancyChart, {
        type: "scatter",
        data: {
            datasets: [{
                label: "Occupancy vs Energy",
                data: points,
                pointRadius: 6
            }]
        },
        options: {
            responsive: true,
            scales: {
                x: {
                    title: {
                        display: true,
                        text: "Occupancy"
                    }
                },
                y: {
                    title: {
                        display: true,
                        text: "Energy Usage (kWh)"
                    }
                }
            }
        }
    });
}

const sustainabilityChart = document.getElementById("sustainabilityChart");

if (sustainabilityChart) {
    const labels = window.analyticsData?.sustainability_labels || [];
    const values = window.analyticsData?.sustainability_values || [];

    new Chart(sustainabilityChart, {
        type: "line",
        data: {
            labels: labels,
            datasets: [{
                label: "Sustainability Score",
                data: values,
                borderWidth: 3,
                tension: 0.4,
                fill: true
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    suggestedMin: 50,
                    suggestedMax: 100
                }
            }
        }
    });
}


// ==========================
// Campus Map Interaction
// ==========================

const buildings = document.querySelectorAll(".building-node");

if (buildings.length > 0) {
    buildings.forEach((building) => {
        building.addEventListener("click", () => {
            const name = building.dataset.name;
            const energy = building.dataset.energy;
            const carbon = building.dataset.carbon;
            const occupancy = building.dataset.occupancy;
            const status = building.dataset.status;
            const recommendation = building.dataset.recommendation;

            document.getElementById("buildingName").textContent = name;
            document.getElementById("buildingEnergy").textContent = energy;
            document.getElementById("buildingCarbon").textContent = carbon;
            document.getElementById("buildingOccupancy").textContent = occupancy;
            document.getElementById("buildingStatus").textContent = status;
            document.getElementById("buildingRecommendation").textContent = recommendation;

            const statusElement = document.getElementById("buildingStatus");
            statusElement.className = "building-status";

            if (status.toLowerCase().includes("high")) {
                statusElement.classList.add("high");
            } else if (status.toLowerCase().includes("moderate")) {
                statusElement.classList.add("moderate");
            } else {
                statusElement.classList.add("efficient");
            }
        });
    });
}


// ==========================
// Wattson AI Assistant
// ==========================

const wattsonForm = document.getElementById("wattsonForm");
const wattsonInput = document.getElementById("wattsonInput");
const chatBox = document.getElementById("chatBox");
const suggestionButtons = document.querySelectorAll(".suggestion-btn");

function formatBotText(text) {
    return text
        .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
        .replace(/^:\s*/gm, "")
        .replace(/\n\s*:\s*/g, "\n")
        .replace(/\n{3,}/g, "\n\n")
        .replace(/\n/g, "<br>");
}

function addMessage(sender, text, type) {
    const message = document.createElement("div");
    message.classList.add("message");

    if (type === "user") {
        message.classList.add("user-message");
    } else {
        message.classList.add("bot-message");
    }

    const formattedText = type === "bot" ? formatBotText(text) : text;

    message.innerHTML = `
        <strong>${sender}</strong>
        <p>${formattedText}</p>
    `;

    chatBox.appendChild(message);
    chatBox.scrollTop = chatBox.scrollHeight;
}

async function askWattson(question) {
    addMessage("You", question, "user");

    try {
        const response = await fetch("/ask-wattson", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ question })
        });

        const result = await response.json();

        if (result.success) {
            addMessage("Wattson", result.answer, "bot");
        } else {
            addMessage("Wattson", result.answer || "Sorry, I could not answer that.", "bot");
        }

    } catch (error) {
        console.error(error);
        addMessage("Wattson", "Something went wrong while connecting to Wattson.", "bot");
    }
}

if (wattsonForm) {
    wattsonForm.addEventListener("submit", function (event) {
        event.preventDefault();

        const question = wattsonInput.value.trim();

        if (!question) return;

        wattsonInput.value = "";
        askWattson(question);
    });
}

if (suggestionButtons.length > 0) {
    suggestionButtons.forEach((button) => {
        button.addEventListener("click", () => {
            const question = button.textContent.trim();
            askWattson(question);
        });
    });
}