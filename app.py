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

    return f"""
    <h1>Support Request Received</h1>
    <p>Thank you, {name}.</p>
    <p>Support Category: {category}</p>
    <p>Your problem: {problem}</p>
    <a href="/">Return to the portal</a>
    """

if __name__ == "__main__":
    app.run(debug=True)
