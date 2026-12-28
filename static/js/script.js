
const descriptionInput = document.getElementById("description");
const amountInput = document.getElementById("amount");
const typeInput = document.getElementById("transactionType");
const categoryInput = document.getElementById("category");
const predictionBox = document.getElementById("prediction");
const form = document.getElementById("transactionForm");
const message = document.getElementById("message");

let predictionTimer;


// Display today's date
document.getElementById("today").textContent =
    new Date().toLocaleDateString("en-IN", {
        day: "numeric",
        month: "long",
        year: "numeric"
    });


// Predict category using ML backend
descriptionInput.addEventListener("input", () => {
    clearTimeout(predictionTimer);

    const description = descriptionInput.value.trim();

    categoryInput.value = "";

    if (!description) {
        predictionBox.textContent =
            "Enter description to predict category";
        return;
    }

    predictionBox.textContent = "AI is predicting...";

    predictionTimer = setTimeout(async () => {
        try {
            const response = await fetch("/predict", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ description })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || "Prediction failed");
            }

            categoryInput.value = data.category;
            predictionBox.textContent =
                "AI Prediction: " + data.category;

        } catch (error) {
            predictionBox.textContent = "Prediction unavailable";
            categoryInput.value = "";
            console.error(error);
        }
    }, 400);
});


// Add a transaction
form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const description = descriptionInput.value.trim();
    const amount = amountInput.value;
    const transactionType = typeInput.value;

    message.textContent = "Saving transaction...";

    try {
        let category = "Income";

        if (transactionType === "Expense") {
            category = categoryInput.value;

            if (!category) {
                message.textContent =
                    "Please wait for AI category prediction.";
                return;
            }
        }

        const response = await fetch("/add_transaction", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                description,
                amount,
                transaction_type: transactionType,
                category
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Could not save transaction");
        }

        message.textContent = data.message;
        message.style.color = "green";

        form.reset();
        categoryInput.value = "";
        predictionBox.textContent =
            "Enter description to predict category";

        await loadDashboard();

    } catch (error) {
        message.textContent = error.message;
        message.style.color = "red";
        console.error(error);
    }
});


// Load dashboard totals
async function loadSummary() {
    const response = await fetch("/summary");
    const data = await response.json();

    document.getElementById("income").textContent =
        formatMoney(data.income);

    document.getElementById("expenses").textContent =
        formatMoney(data.expenses);

    document.getElementById("balance").textContent =
        formatMoney(data.balance);
}


// Load transaction history
async function loadTransactions() {
    const response = await fetch("/transactions");
    const transactions = await response.json();

    const list = document.getElementById("transactionList");
    list.innerHTML = "";

    if (transactions.length === 0) {
        list.innerHTML =
            '<tr><td colspan="5">No transactions yet</td></tr>';
        return;
    }

    transactions.forEach(transaction => {
        const row = document.createElement("tr");

        
const values = [
    transaction.description,
    formatMoney(transaction.amount),
    transaction.transaction_type,
    transaction.category,
    transaction.date
];

values.forEach(value => {
    const cell = document.createElement("td");
    cell.textContent = value;
    row.appendChild(cell);
});

const actionCell = document.createElement("td");
const deleteButton = document.createElement("button");

deleteButton.textContent = "Delete";
deleteButton.className = "delete-button";

deleteButton.addEventListener("click", () => {
    deleteTransaction(transaction.id);
});

actionCell.appendChild(deleteButton);
row.appendChild(actionCell);

list.appendChild(row);

    });
}


// Format currency
function formatMoney(amount) {
    return Number(amount).toLocaleString("en-IN", {
        style: "currency",
        currency: "INR"
    });
}


// Refresh dashboard
async function loadDashboard() {
    try {
        await loadSummary();
        await loadTransactions();
        await loadCategorySummary();
    } catch (error) {
        console.error("Dashboard loading error:", error);
    }
}


// Initial dashboard loading
loadDashboard();

// Load category-wise expense analytics
async function loadCategorySummary() {
    const container = document.getElementById("categoryBars");

    try {
        const response = await fetch("/category_summary");

        if (!response.ok) {
            throw new Error("Could not load analytics");
        }

        const categories = await response.json();

        container.innerHTML = "";

        if (categories.length === 0) {
            container.textContent = "No expense data available yet.";
            return;
        }

        const maxAmount = Math.max(
            ...categories.map(item => Number(item.amount))
        );

        categories.forEach(item => {
            const row = document.createElement("div");
            row.className = "category-row";

            const heading = document.createElement("div");
            heading.className = "category-heading";

            const name = document.createElement("span");
            name.textContent = item.category;

            const amount = document.createElement("strong");
            amount.textContent = formatMoney(item.amount);

            heading.append(name, amount);

            const track = document.createElement("div");
            track.className = "bar-track";

            const bar = document.createElement("div");
            bar.className = "bar-fill";
            bar.style.width =
                (Number(item.amount) / maxAmount * 100) + "%";

            track.appendChild(bar);
            row.append(heading, track);
            container.appendChild(row);
        });

    } catch (error) {
        container.textContent = "Unable to load analytics.";
        console.error(error);
    }
}

// Delete a transaction
async function deleteTransaction(id) {
    const confirmed = confirm(
        "Are you sure you want to delete this transaction?"
    );

    if (!confirmed) return;

    try {
        const response = await fetch(
            `/delete_transaction/${id}`,
            { method: "DELETE" }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Delete failed");
        }

        alert(data.message);
        await loadDashboard();

    } catch (error) {
        alert(error.message);
        console.error(error);
    }
}
