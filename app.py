import os
import joblib
import pandas as pd
import requests
from dotenv import load_dotenv
from io import BytesIO
from datetime import datetime
from fpdf import FPDF
from data_utils import get_dashboard_data, get_analytics_data, get_report_data, get_campus_data, get_home_data
from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for, session
load_dotenv()

app = Flask(__name__)
app.secret_key = "intelliwatt_secret_key"

@app.context_processor
def inject_user_details():
    return {
        "current_user_name": session.get("user_name", "User"),
        "current_user_role": session.get("user_role", "Guest")
    }

USERS_FILE = "users.json"


def load_users():
    if not os.path.exists(USERS_FILE):
        return []

    import json

    with open(USERS_FILE, "r") as file:
        return json.load(file)


def save_users(users):
    import json

    with open(USERS_FILE, "w") as file:
        json.dump(users, file, indent=4)


ROLE_ACCESS = {
    "dashboard": ["Admin", "Faculty"],
    "prediction": ["Admin", "Faculty"],
    "predict_energy": ["Admin", "Faculty"],
    "analytics": ["Admin", "Faculty"],
    "campus": ["Admin", "Faculty", "Student"],
    "report": ["Admin"],
    "download_report": ["Admin"],
    "wattson": ["Admin", "Faculty", "Student"],
    "ask_wattson": ["Admin", "Faculty", "Student"],
}


def get_role_home():
    user_role = session.get("user_role")

    if user_role == "Student":
        return "campus"

    return "dashboard"


@app.before_request
def protect_pages():
    endpoint = request.endpoint

    if endpoint in ROLE_ACCESS:
        if not session.get("logged_in"):
            return redirect(url_for("login"))

        user_role = session.get("user_role")

        if user_role not in ROLE_ACCESS[endpoint]:
            return render_template(
                "access_denied.html",
                user_role=user_role
            ), 403

MODEL_PATH = os.path.join("model", "energy_model.pkl")

energy_model = None

if os.path.exists(MODEL_PATH):
    energy_model = joblib.load(MODEL_PATH)
    print("ML model loaded successfully.")
else:
    print("Warning: ML model not found. Please run train_model.py first.")


@app.route("/")
def home():
    home_data = get_home_data()
    return render_template("index.html", home_data=home_data)


@app.route("/dashboard")
def dashboard():
    dashboard_data = get_dashboard_data()

    user_name = session.get("user_name", "User")
    user_role = session.get("user_role", "User")

    return render_template(
        "dashboard.html",
        dashboard_data=dashboard_data,
        user_name=user_name,
        user_role=user_role
    )


@app.route("/prediction")
def prediction():
    return render_template("prediction.html")

@app.route("/analytics")
def analytics():
    analytics_data = get_analytics_data()
    return render_template("analytics.html", analytics_data=analytics_data)

@app.route("/campus")
def campus():
    campus_data = get_campus_data()
    return render_template("campus.html", campus_data=campus_data)

@app.route("/report")
def report():
    report_data = get_report_data()
    return render_template("report.html", report_data=report_data)


def get_usage_status(predicted_energy):
    if predicted_energy > 8500:
        return "High Usage"
    elif predicted_energy > 6000:
        return "Moderate Usage"
    return "Efficient"


def get_recommendation(department, predicted_energy):
    if predicted_energy > 8500:
        return (
            f"{department} is expected to consume high energy. "
            "Reduce AC usage during low occupancy hours, shut down unused systems after 5 PM, "
            "and monitor peak-hour equipment usage."
        )

    if predicted_energy > 6000:
        return (
            f"{department} shows moderate energy usage. "
            "Optimize lighting schedules, monitor lab equipment, and encourage energy-saving practices."
        )

    return (
        f"{department} is performing efficiently. "
        "Continue current energy-saving practices and keep monitoring monthly trends."
    )


@app.route("/predict", methods=["POST"])
def predict_energy():
    try:
        if energy_model is None:
            return jsonify({
                "success": False,
                "error": "ML model is not loaded. Please run train_model.py first."
            }), 500

        data = request.get_json()

        month = data.get("month")
        department = data.get("department")
        occupancy = float(data.get("occupancy"))
        working_days = float(data.get("workingDays"))
        previous_usage = float(data.get("previousUsage"))

        input_data = pd.DataFrame([{
            "Month": month,
            "Department": department,
            "Occupancy": occupancy,
            "Working_Days": working_days,
            "Previous_Month_Consumption": previous_usage
        }])

        predicted_energy = energy_model.predict(input_data)[0]
        predicted_energy = round(float(predicted_energy), 2)

        carbon_emission = round(predicted_energy * 0.82, 2)

        status = get_usage_status(predicted_energy)
        recommendation = get_recommendation(department, predicted_energy)

        return jsonify({
            "success": True,
            "predicted_energy": predicted_energy,
            "carbon_emission": carbon_emission,
            "status": status,
            "recommendation": recommendation
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

@app.route("/download-report")
def download_report():
    report_data = get_report_data()

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    def safe_text(text):
        return (
            str(text)
            .replace("CO₂", "CO2")
            .replace("₹", "Rs.")
            .replace("–", "-")
            .replace("—", "-")
            .replace("’", "'")
            .replace("“", '"')
            .replace("”", '"')
        )

    # Header
    pdf.set_font("Arial", "B", 20)
    pdf.cell(0, 12, "IntelliWatt ESG Report", ln=True)

    pdf.set_font("Arial", "", 12)
    pdf.cell(
        0,
        8,
        safe_text("AI-Powered Smart Energy Management for Sustainable Campus Operations"),
        ln=True,
    )
    pdf.cell(
        0,
        8,
        f"Report Month: {report_data['latest_month']} {report_data['latest_year']}",
        ln=True,
    )
    pdf.cell(
        0,
        8,
        f"Generated on: {datetime.now().strftime('%d %B %Y')}",
        ln=True,
    )

    pdf.ln(8)

    # Summary
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "1. Campus Energy Summary", ln=True)

    pdf.set_font("Arial", "", 12)
    pdf.multi_cell(
        0,
        8,
        safe_text(
            f"In {report_data['latest_month']} {report_data['latest_year']}, "
            f"the campus recorded a total energy consumption of "
            f"{report_data['total_energy']} kWh. The highest energy usage was "
            f"observed in {report_data['highest_department']}, while "
            f"{report_data['best_department']} showed the most efficient performance."
        ),
    )

    pdf.ln(4)

    # Key Metrics
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "2. Key Sustainability Metrics", ln=True)

    pdf.set_font("Arial", "B", 12)
    pdf.cell(80, 8, "Metric", border=1)
    pdf.cell(0, 8, "Value", border=1, ln=True)

    pdf.set_font("Arial", "", 12)

    metrics = [
        ("Total Energy Used", f"{report_data['total_energy']} kWh"),
        ("Carbon Emission", f"{report_data['total_carbon_tons']} tons CO2"),
        ("Sustainability Score", f"{report_data['sustainability_score']}/100"),
        ("Potential Energy Saving", f"{report_data['potential_saving_percent']}%"),
        ("Highest Usage Block", report_data["highest_department"]),
        ("Best Performing Block", report_data["best_department"]),
    ]

    for label, value in metrics:
        pdf.cell(80, 8, safe_text(label), border=1)
        pdf.cell(0, 8, safe_text(value), border=1, ln=True)

    pdf.ln(6)

    # Department Findings
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "3. Department-wise Findings", ln=True)

    pdf.set_font("Arial", "B", 11)
    pdf.cell(70, 8, "Department", border=1)
    pdf.cell(45, 8, "Usage", border=1)
    pdf.cell(35, 8, "Carbon", border=1)
    pdf.cell(0, 8, "Status", border=1, ln=True)

    pdf.set_font("Arial", "", 10)

    for item in report_data["department_findings"]:
        pdf.cell(70, 8, safe_text(item["department"]), border=1)
        pdf.cell(45, 8, safe_text(f"{item['usage']} kWh"), border=1)
        pdf.cell(35, 8, safe_text(f"{item['carbon']} tons"), border=1)
        pdf.cell(0, 8, safe_text(item["status"]), border=1, ln=True)

    pdf.ln(6)

    # Recommendations
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "4. Wattson AI Recommendations", ln=True)

    pdf.set_font("Arial", "", 12)

    for index, recommendation in enumerate(report_data["recommendations"], start=1):
        pdf.multi_cell(0, 8, safe_text(f"{index}. {recommendation}"))

    pdf.ln(4)

    # ESG Breakdown
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "5. ESG Score Breakdown", ln=True)

    pdf.set_font("Arial", "", 12)

    scores = [
        ("Energy Efficiency", f"{report_data['energy_efficiency']}%"),
        ("Carbon Performance", f"{report_data['carbon_performance']}%"),
        ("Occupancy Utilization", f"{report_data['occupancy_utilization']}%"),
        ("Student Engagement", f"{report_data['student_engagement']}%"),
    ]

    for label, value in scores:
        pdf.cell(80, 8, safe_text(label), border=1)
        pdf.cell(0, 8, safe_text(value), border=1, ln=True)

    pdf.ln(6)

    # Impact Highlights
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "6. Impact Highlights", ln=True)

    pdf.set_font("Arial", "", 12)

    for index, impact in enumerate(report_data["impact_highlights"], start=1):
        pdf.multi_cell(0, 8, safe_text(f"{index}. {impact}"))

    pdf.ln(4)

    # Final Summary
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "7. ESG Impact Summary", ln=True)

    pdf.set_font("Arial", "", 12)
    pdf.multi_cell(
        0,
        8,
        safe_text(
            "IntelliWatt supports sustainable campus operations by combining "
            "energy analytics, machine learning prediction, carbon emission tracking, "
            "and AI-based recommendations. The platform helps institutions identify "
            "high-energy zones, reduce wastage, lower carbon footprint, and promote "
            "a greener campus culture."
        ),
    )

    pdf_bytes = pdf.output(dest="S").encode("latin-1")
    buffer = BytesIO(pdf_bytes)
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="IntelliWatt_ESG_Report.pdf",
        mimetype="application/pdf",
    )

@app.route("/wattson")
def wattson():
    return render_template("wattson.html")


def get_rule_based_wattson_answer(question):
    question = question.lower()

    dashboard_data = get_dashboard_data()
    analytics_data = get_analytics_data()
    report_data = get_report_data()

    if "highest" in question or "most energy" in question or "maximum" in question:
        return (
            f"{analytics_data['highest_department']} used the most energy in "
            f"{analytics_data['latest_month']} {analytics_data['latest_year']}, "
            f"with {analytics_data['highest_usage']} kWh consumption."
        )

    if "lowest" in question or "efficient" in question or "best" in question:
        return (
            f"{analytics_data['best_department']} is the most efficient block, "
            f"with only {analytics_data['best_usage']} kWh usage."
        )

    if "carbon" in question or "co2" in question or "emission" in question:
        return (
            f"The total carbon emission for {report_data['latest_month']} "
            f"{report_data['latest_year']} is {report_data['total_carbon_tons']} tons CO₂."
        )

    if "score" in question or "sustainability" in question:
        return (
            f"The current campus sustainability score is "
            f"{report_data['sustainability_score']}/100."
        )

    if "reduce" in question or "save" in question or "recommend" in question:
        answer = "Here are Wattson's top recommendations:\n\n"
        for index, rec in enumerate(report_data["recommendations"][:4], start=1):
            answer += f"{index}. {rec}\n"
        return answer

    return (
        f"In {report_data['latest_month']} {report_data['latest_year']}, "
        f"the campus consumed {report_data['total_energy']} kWh and emitted "
        f"{report_data['total_carbon_tons']} tons CO₂. "
        f"{report_data['highest_department']} had the highest usage, while "
        f"{report_data['best_department']} performed most efficiently."
    )


def build_wattson_context():
    dashboard_data = get_dashboard_data()
    analytics_data = get_analytics_data()
    report_data = get_report_data()

    top_departments = report_data["department_findings"][:5]

    department_summary = "\n".join(
        [
            f"- {item['department']}: {item['usage']} kWh, "
            f"{item['carbon']} tons CO2, status: {item['status']}"
            for item in top_departments
        ]
    )

    recommendations = "\n".join(
        [f"- {rec}" for rec in report_data["recommendations"]]
    )

    return f"""
You are Wattson, the AI sustainability assistant for IntelliWatt.

Use ONLY the campus energy data below. Do not invent values.

Month: {report_data['latest_month']} {report_data['latest_year']}
Total Energy: {report_data['total_energy']} kWh
Total Carbon Emission: {report_data['total_carbon_tons']} tons CO2
Sustainability Score: {report_data['sustainability_score']}/100
Highest Usage Department: {report_data['highest_department']}
Best Performing Department: {report_data['best_department']}
Potential Energy Saving: {report_data['potential_saving_percent']}%

Top Department Findings:
{department_summary}

Recommendations:
{recommendations}

Answer in a clear, friendly, student-project demo style.

Formatting rules:
Do not use markdown symbols like **, #, -, bullet points, or tables.
Do not put numbers alone on separate lines.
Use this clean format only:

Short Title

1. Department Name
Energy usage: value
Carbon emission: value
Status: value
Action 1: simple action
Action 2: simple action
Action 3: simple action

Keep the answer concise, clean, and easy to read.
Do not start any line with a colon.
"""


def get_ai_wattson_answer(question):
    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

    if not api_key:
        return None

    context = build_wattson_context()

    url = "https://api.groq.com/openai/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": context,
            },
            {
                "role": "user",
                "content": question,
            },
        ],
        "temperature": 0.4,
        "max_tokens": 350,
    }

    response = requests.post(url, headers=headers, json=payload, timeout=20)
    response.raise_for_status()

    result = response.json()
    return result["choices"][0]["message"]["content"]


@app.route("/ask-wattson", methods=["POST"])
def ask_wattson():
    try:
        data = request.get_json()
        question = data.get("question", "").strip()

        if not question:
            return jsonify({
                "success": False,
                "answer": "Please ask a valid question."
            }), 400

        try:
            ai_answer = get_ai_wattson_answer(question)

            if ai_answer:
                return jsonify({
                    "success": True,
                    "answer": ai_answer,
                    "source": "ai"
                })

        except Exception as ai_error:
            print("AI API failed. Using fallback:", ai_error)

        fallback_answer = get_rule_based_wattson_answer(question)

        return jsonify({
            "success": True,
            "answer": fallback_answer,
            "source": "fallback"
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "answer": f"Wattson could not process that question. Error: {str(e)}"
        }), 400
    
@app.route("/register", methods=["GET", "POST"])
def register():
    error = None

    if request.method == "POST":
        full_name = request.form.get("full_name")
        email = request.form.get("email")
        password = request.form.get("password")
        role = request.form.get("role")

        users = load_users()

        for user in users:
            if user["email"] == email:
                error = "This email is already registered."
                return render_template("register.html", error=error)

        users.append({
            "full_name": full_name,
            "email": email,
            "password": password,
            "role": role
        })

        save_users(users)

        return redirect(url_for("login", registered="true"))

    return render_template("register.html", error=error)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    registered = request.args.get("registered")

    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        users = load_users()

        for user in users:
            if user["email"] == email and user["password"] == password:
                session["logged_in"] = True
                session["user_email"] = user["email"]
                session["user_name"] = user["full_name"]
                session["user_role"] = user["role"]

                return redirect(url_for(get_role_home()))

        error = "Invalid email or password."

    return render_template("login.html", error=error, registered=registered)


@app.route("/demo")
def demo():
    return redirect(url_for("home") + "#features")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)