import sqlite3
from flask import Flask, render_template, request

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/submit", methods=["POST"])
def submit():
    name = request.form.get("name")
    category = request.form.get("category")
    problem = request.form.get("problem")
    connection = sqlite3.connect(
    app.config.get("DATABASE", "database/support.db")
)
    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO support_requests (name, category, problem) VALUES (?, ?, ?)",
        (name, category, problem)
    )

    connection.commit()
    connection.close()

    return f"""
    <h1>Support Request Received</h1>
    <p>Thank you, {name}.</p>
    <p>Support Category: {category}</p>
    <p>Your problem: {problem}</p>
    <a href="/">Return to the portal</a>
    """

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
