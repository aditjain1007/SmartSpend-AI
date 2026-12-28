
from flask import Flask, render_template, request, jsonify
import sqlite3
import pickle
import os
from datetime import date

from database import create_table, get_connection

app = Flask(__name__)

# Create database table
create_table()

# Load trained machine learning model
MODEL_PATH = os.path.join("ml_model", "expense_model.pkl")

with open(MODEL_PATH, "rb") as file:
    model = pickle.load(file)


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Predict expense category using ML

@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json()
    description = data.get("description", "").strip()

    if not description:
        return jsonify({"error": "Enter a description"}), 400

    # Check whether the description contains known words
    vectorizer = model.named_steps["vectorizer"]
    transformed_text = vectorizer.transform([description])

    if transformed_text.nnz == 0:
        return jsonify({"category": "Other"})

    # Get prediction confidence
    probabilities = model.predict_proba([description])[0]
    confidence = max(probabilities)

    if confidence < 0.30:
        category = "Other"
    else:
        category = model.classes_[probabilities.argmax()]

    return jsonify({
        "category": category,
        "confidence": round(float(confidence) * 100, 2)
    })




# Add transaction
@app.route("/add_transaction", methods=["POST"])
def add_transaction():
    data = request.get_json()

    description = data.get("description", "").strip()
    amount = data.get("amount")
    transaction_type = data.get("transaction_type", "").strip()
    category = data.get("category", "").strip()

    if not description or not category or transaction_type not in ["Income", "Expense"]:
        return jsonify({"error": "Invalid transaction details"}), 400

    try:
        amount = float(amount)
        if amount <= 0:
            raise ValueError
    except (TypeError, ValueError):
        return jsonify({"error": "Enter a valid positive amount"}), 400

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO transactions
        (description, amount, transaction_type, category, date)
        VALUES (?, ?, ?, ?, ?)
    """, (description, amount, transaction_type, category, date.today().isoformat()))

    conn.commit()
    conn.close()

    return jsonify({"message": "Transaction added successfully!"})


# Get all transactions
@app.route("/transactions", methods=["GET"])
def transactions():
    conn = get_connection()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM transactions ORDER BY id DESC")
    rows = cursor.fetchall()

    result = [dict(row) for row in rows]
    conn.close()

    return jsonify(result)


# Dashboard summary
@app.route("/summary", methods=["GET"])
def summary():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            COALESCE(SUM(CASE WHEN transaction_type='Income' THEN amount ELSE 0 END), 0),
            COALESCE(SUM(CASE WHEN transaction_type='Expense' THEN amount ELSE 0 END), 0)
        FROM transactions
    """)

    income, expenses = cursor.fetchone()
    conn.close()

    return jsonify({
        "income": income,
        "expenses": expenses,
        "balance": income - expenses
    })


# Category-wise expense summary
@app.route("/category_summary", methods=["GET"])
def category_summary():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT category, SUM(amount)
        FROM transactions
        WHERE transaction_type = 'Expense'
        GROUP BY category
        ORDER BY SUM(amount) DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    result = [
        {"category": row[0], "amount": row[1]}
        for row in rows
    ]

    return jsonify(result)

# Delete a transaction
@app.route("/delete_transaction/<int:transaction_id>", methods=["DELETE"])
def delete_transaction(transaction_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM transactions WHERE id = ?",
        (transaction_id,)
    )

    deleted = cursor.rowcount

    conn.commit()
    conn.close()

    if deleted == 0:
        return jsonify({"error": "Transaction not found"}), 404

    return jsonify({"message": "Transaction deleted successfully!"})

if __name__ == "__main__":
    app.run(debug=True)
