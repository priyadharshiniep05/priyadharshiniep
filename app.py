"""
Priyadharshini E P — Portfolio Website
Flask application: serves pages, handles contact form, manages certificates.
"""

import os
import json
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify

# ---------------------------------------------------------------------------
# App Configuration
# ---------------------------------------------------------------------------
app = Flask(__name__)
app.secret_key = "portfolio-secret-key-change-in-production"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "contact_messages.db")
CERT_DIR = os.path.join(BASE_DIR, "static", "certificates")
CERT_JSON = os.path.join(BASE_DIR, "certificates.json")

# ---------------------------------------------------------------------------
# Content Data — edit here to update the site
# ---------------------------------------------------------------------------

PROFILE = {
    "name": "Priyadharshini E P",
    "location": "Bangalore, India",
    "email": "priyadharshiniep05@gmail.com",
    "phone": "7259905558",
    "linkedin": "https://www.linkedin.com/in/priyadharshiniep",
    "github": "https://github.com/priyadharshiniep05",
    "title": "Priyadharshini E P — Portfolio",
    "tagline": "Engineering student & developer crafting intelligent systems at the intersection of machine learning, computer vision, and IoT.",
    "summary": (
        "I am a driven and curious engineering student at K S Institute of Technology, Bangalore, "
        "passionate about building real-world solutions that merge software intelligence with hardware precision. "
        "My work spans from drowsiness-detection systems using computer vision and deep learning, to IoT-powered "
        "environmental monitoring platforms and AI-driven healthcare companions. I thrive at the crossroads of "
        "machine learning, embedded systems, and full-stack development — designing products that are not just "
        "functional, but meaningfully impactful. Whether it's training YOLO models to keep drivers safe, building "
        "real-time dashboards for water quality, or engineering empathetic AI caregivers, I bring a blend of technical "
        "depth and creative problem-solving to every project."
    ),
    "education": {
        "degree": "Bachelor of Engineering",
        "institution": "K S Institute of Technology",
        "year": "2027",
        "location": "Bangalore, India",
    },
}

SKILLS = [
    {
        "category": "Languages & Frameworks",
        "icon": "⟨/⟩",
        "items": [
            "Python", "C", "C++", "Java", "HTML5", "CSS3",
            "JavaScript", "Flask", "OpenCV", "SQL",
        ],
    },
    {
        "category": "ML & Computer Vision",
        "icon": "◎",
        "items": [
            "TensorFlow", "Keras", "PyTorch", "YOLO",
            "MediaPipe", "Scikit-learn", "CNNs",
            "Transfer Learning", "Data Augmentation",
        ],
    },
    {
        "category": "Infra & DevOps",
        "icon": "⚙",
        "items": [
            "Git", "GitHub", "Docker", "Linux",
            "Firebase", "REST APIs", "Streamlit",
            "Jupyter", "VS Code",
        ],
    },
    {
        "category": "Hardware & Platforms",
        "icon": "◈",
        "items": [
            "Arduino", "Raspberry Pi", "ESP32",
            "IoT Sensors", "ThingSpeak", "Blynk",
            "Serial Communication", "Embedded C",
        ],
    },
]

PROJECTS = [
    {
        "name": "Yawns to YOLO",
        "year": "2025",
        "description": (
            "A real-time driver drowsiness detection system leveraging YOLOv8 object detection "
            "trained on custom datasets of eye and mouth states. The system monitors facial landmarks "
            "via a webcam feed, classifies drowsiness levels, and triggers audio-visual alerts to "
            "prevent accidents. Built with a Streamlit dashboard for live monitoring and analytics."
        ),
        "stack": ["Python", "YOLOv8", "OpenCV", "Streamlit", "MediaPipe"],
        "github": "https://github.com/priyadharshiniep05/Yawns-to-Yolo.git",
    },
    {
        "name": "NoNap",
        "year": "2024",
        "description": (
            "An intelligent drowsiness detection system using computer vision and deep learning to "
            "monitor driver alertness in real time. Utilizes facial landmark detection with MediaPipe "
            "and a custom-trained CNN to classify eye states, triggering immediate alerts when drowsiness "
            "patterns are detected. Designed for deployment on edge devices."
        ),
        "stack": ["Python", "TensorFlow", "OpenCV", "MediaPipe", "CNN"],
        "github": "https://github.com/priyadharshiniep05/NoNap.git",
    },
    {
        "name": "Tracksy",
        "year": "2024",
        "description": (
            "A personal finance tracking application with an intuitive interface for managing expenses, "
            "income, and budgets. Features interactive charts and category-based analytics, powered by "
            "a Flask backend with persistent data storage. Clean UI with responsive design for seamless "
            "mobile and desktop usage."
        ),
        "stack": ["Python", "Flask", "SQLite", "HTML/CSS", "JavaScript", "Chart.js"],
        "github": "https://github.com/priyadharshiniep05/Tracksy.git",
    },
    {
        "name": "AquaAlert",
        "year": "2024",
        "description": (
            "An IoT-based water quality monitoring system using Arduino and multiple sensors (pH, "
            "turbidity, temperature, TDS) to measure real-time water parameters. Data is transmitted "
            "to a cloud dashboard via ThingSpeak for remote monitoring, with automated SMS/email alerts "
            "when parameters exceed safe thresholds."
        ),
        "stack": ["Arduino", "IoT Sensors", "ThingSpeak", "C++", "Python"],
        "github": "https://github.com/priyadharshiniep05/AquaAlert.git",
    },
    {
        "name": "CareBridge",
        "year": "2024",
        "description": (
            "An AI-powered healthcare companion designed to bridge the gap between patients and "
            "care providers. Features include a conversational AI chatbot for preliminary symptom "
            "assessment, medication reminders, and a dashboard for tracking health metrics over time. "
            "Built with empathy-driven design principles for accessibility."
        ),
        "stack": ["Python", "Flask", "Firebase", "REST API", "HTML/CSS", "JavaScript"],
        "github": "https://github.com/priyadharshiniep05/CareBridge.git",
    },
]

# ---------------------------------------------------------------------------
# Database Helpers
# ---------------------------------------------------------------------------

def init_db():
    """Create the contact_messages table if it doesn't exist."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def save_message(name, email, message):
    """Insert a contact form submission into the database."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO messages (name, email, message, created_at) VALUES (?, ?, ?, ?)",
        (name, email, message, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def get_messages():
    """Retrieve all contact form submissions."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM messages ORDER BY created_at DESC").fetchall()
    conn.close()
    return rows


# ---------------------------------------------------------------------------
# Certificate Scanner
# ---------------------------------------------------------------------------

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}


def scan_certificates():
    """
    Scan /static/certificates/ folder and merge with certificates.json.
    Returns a list of dicts: [{"name": "...", "file": "...", "path": "..."}]
    """
    certificates = []
    json_map = {}

    # Load optional JSON config
    if os.path.exists(CERT_JSON):
        try:
            with open(CERT_JSON, "r") as f:
                json_data = json.load(f)
                for entry in json_data:
                    json_map[entry.get("file", "")] = entry.get("name", "")
        except (json.JSONDecodeError, KeyError):
            pass

    # Scan the certificates directory
    if os.path.exists(CERT_DIR):
        for filename in sorted(os.listdir(CERT_DIR)):
            ext = os.path.splitext(filename)[1].lower()
            if ext in ALLOWED_EXTENSIONS:
                # Use JSON name if available, otherwise clean up filename
                name = json_map.get(filename, "")
                if not name:
                    name = os.path.splitext(filename)[0]
                    name = name.replace("-", " ").replace("_", " ").title()

                certificates.append({
                    "name": name,
                    "file": filename,
                    "path": f"certificates/{filename}",
                })

    return certificates


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    """Single-page portfolio containing all sections."""
    certs = scan_certificates()
    return render_template(
        "index.html", 
        profile=PROFILE, 
        skills=SKILLS, 
        projects=PROJECTS, 
        certificates=certs
    )


@app.route("/about")
def about():
    """Redirect to the About section on the single-page."""
    return redirect(url_for("index", _anchor="about"))


@app.route("/projects")
def projects():
    """Redirect to the Projects section on the single-page."""
    return redirect(url_for("index", _anchor="projects"))


@app.route("/certificates")
def certificates():
    """Redirect to the Certificates section on the single-page."""
    return redirect(url_for("index", _anchor="certificates"))


@app.route("/contact", methods=["GET", "POST"])
def contact():
    """Handle contact submissions and redirect to Contact section on index."""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()

        # Basic validation
        if not name or not email or not message:
            flash("Please fill in all fields.", "error")
            return redirect(url_for("index", _anchor="contact"))

        # Save to database
        try:
            save_message(name, email, message)
            flash("Thank you! Your message has been sent.", "success")
        except Exception as e:
            flash("Something went wrong. Please try again.", "error")
            print(f"DB Error: {e}")

        return redirect(url_for("index", _anchor="contact"))

    return redirect(url_for("index", _anchor="contact"))


@app.route("/admin/messages")
def admin_messages():
    """Simple admin view for contact form submissions."""
    messages = get_messages()
    return render_template("admin_messages.html", messages=messages, profile=PROFILE)


# ---------------------------------------------------------------------------
# Initialize & Run
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
