import os
import sqlite3
from flask import Flask, render_template, request

app = Flask(__name__)

# Allow the database location to be configured for each environment
app.config["DATABASE"] = os.environ.get(
    "DATABASE_PATH",
    "database/support.db"
)

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/submit", methods=["POST"])
def submit():
    name = request.form.get("name")
    email = request.form.get("email")
    telephone = request.form.get("telephone")
    category = request.form.get("category")
    problem = request.form.get("problem")

    connection = sqlite3.connect(app.config["DATABASE"])
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO support_requests
        (name, email, telephone, category, problem)
        VALUES (?, ?, ?, ?, ?)
        """,
        (name, email, telephone, category, problem)
    )

    connection.commit()
    connection.close()

    return f"""
    <h1>Support Request Received</h1>
    <p>Thank you, {name}.</p>
    <p>Email Address: {email}</p>
    <p>Telephone Number: {telephone}</p>
    <p>Support Category: {category}</p>
    <p>Your problem: {problem}</p>
    <a href="/">Return to the portal</a>
    """


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=False)

