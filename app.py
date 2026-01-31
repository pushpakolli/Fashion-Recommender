from flask import Flask, render_template, request, jsonify
import requests
import os
import smtplib
from email.message import EmailMessage
from datetime import datetime
import json

app = Flask(__name__)

# ---------------- CONFIG ---------------- #
SERPAPI_KEY = "035dd5ec60c3980eeccf63dc45d027900a494c84a21f140cd6c800e88561de7a"
SERPAPI_URL = "https://serpapi.com/search.json"

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Ensure message.json exists
if not os.path.exists("message.json"):
    with open("message.json", "w") as f:
        json.dump([], f, indent=4)

# ---------------- EMAIL CONFIG ---------------- #
EMAIL_ADDRESS = "sivanibatchu4@gmail.com"
EMAIL_PASSWORD = "YOUR_APP_PASSWORD"
RECEIVER_EMAIL = "sivanibatchu4@gmail.com"

# ---------------- SERP API FUNCTION ---------------- #
def get_images(query):
    params = {
        "engine": "google_images",
        "q": query,
        "api_key": SERPAPI_KEY,
        "num": 12
    }
    response = requests.get(SERPAPI_URL, params=params)
    data = response.json()
    return data.get("images_results", [])

# ---------------- ROUTES ---------------- #
@app.route("/")
def home():
    return render_template("home.html")

@app.route("/index", methods=["GET", "POST"])
def index():
    images = []
    if request.method == "POST":
        search_query = request.form.get("query")
        file = request.files.get("image")
        if search_query and search_query.strip():
            images = get_images(search_query + " clothing")
        elif file and file.filename:
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
            file.save(filepath)
            name = file.filename.lower()
            if "jean" in name:
                keyword = "jeans clothing"
            elif "shirt" in name:
                keyword = "men shirt clothing"
            elif "top" in name:
                keyword = "women tops clothing"
            elif "saree" in name:
                keyword = "indian saree clothing"
            else:
                keyword = "fashion clothing"
            images = get_images(keyword)
    return render_template("index.html", images=images)

@app.route("/login")
def login():
    return render_template("login.html")

@app.route("/signup")
def signup():
    return render_template("signup.html")

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/contact")
def contact():
    return render_template("contact.html")

@app.route("/wish")
def wish():
    return render_template("wish.html")

# ---------------- CONTACT FORM HANDLER ---------------- #
@app.route("/send-message", methods=["POST"])
def send_message():
    name = request.form.get("name")
    email = request.form.get("email")
    subject = request.form.get("subject")
    message = request.form.get("message")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Save message to JSON file
    new_message = {
        "name": name,
        "email": email,
        "subject": subject,
        "message": message,
        "timestamp": timestamp
    }

    try:
        with open("message.json", "r") as f:
            messages = json.load(f)
    except:
        messages = []

    messages.append(new_message)

    with open("message.json", "w") as f:
        json.dump(messages, f, indent=4)

    # Send email
    msg = EmailMessage()
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = RECEIVER_EMAIL
    msg["Subject"] = f"Fashionist Contact: {subject}"
    msg.set_content(
        f"New Contact Message Received\n\n"
        f"Name: {name}\nEmail: {email}\nSubject: {subject}\nMessage:\n{message}"
    )

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.send_message(msg)
    except Exception as e:
        print("Email sending failed:", e)

    return jsonify({"success": True, "message": "Message sent successfully!"})

# ---------------- RUN APP ---------------- #
if __name__ == "__main__":
    app.run(debug=True)
