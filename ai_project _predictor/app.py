from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import joblib
import numpy as np
import os

app = Flask(__name__)
CORS(app)

# Load trained model
model_path = os.path.join("models", "project_model.joblib")
model = joblib.load(model_path)

# Temporary session-like storage (for simplicity)
project_sessions = {}

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        user_id = data.get("user_id", "default")
        message = data.get("message", "").lower()

        # Initialize session if not exists
        if user_id not in project_sessions:
            project_sessions[user_id] = {
                "description": None,
                "team_size": None,
                "features": None,
                "complexity": None
            }

        session = project_sessions[user_id]

        # Save description if not already saved
        if session["description"] is None and len(message) > 10:
            session["description"] = message

        # Check for team size
        if session["team_size"] is None:
            for word in message.split():
                if word.isdigit() and int(word) > 0:
                    session["team_size"] = int(word)
            if session["team_size"] is None:
                return jsonify({"reply": "Could you please tell me the **number of developers** for your project?", "chart_data": {}})

        # Check for number of features
        if session["features"] is None:
            for word in message.split():
                if word.isdigit() and int(word) > 1:
                    session["features"] = int(word)
            if session["features"] is None:
                return jsonify({"reply": "How many **features** do you plan to include in the project?", "chart_data": {}})

        # Decide complexity based on description length
        if session["complexity"] is None:
            if "complex" in session["description"]:
                session["complexity"] = 5
            elif "simple" in session["description"]:
                session["complexity"] = 1
            else:
                session["complexity"] = 3

        # All info available, predict
        prediction = model.predict([[session["complexity"], session["team_size"], session["features"]]])[0]
        estimated_cost = round(prediction[0], 2)
        estimated_timeline = round(prediction[1], 1)

        # Build bot reply
        reply = f"""
🧠 Project Analysis:

**Description:** {session['description']}
**Team Size:** {session['team_size']}
**Features:** {session['features']}
**Complexity:** {session['complexity']}

💰 **Estimated Cost:** ₹{estimated_cost:,}
⏳ **Estimated Timeline:** {estimated_timeline} weeks

**Pros:** Better scalability, clear feature plan.
**Cons:** Moderate development cost, possible timeline risk if scope increases.
**Risks:** Delays due to underestimated complexity, integration challenges.
"""

        # Charts
        chart_data = {
            "cost_labels": ["Development", "Design", "Testing", "Project Mgmt"],
            "cost_values": [
                estimated_cost * 0.6,
                estimated_cost * 0.15,
                estimated_cost * 0.15,
                estimated_cost * 0.1,
            ],
            "time_labels": ["Planning", "Development", "Testing", "Deployment"],
            "time_values": [
                estimated_timeline * 0.2,
                estimated_timeline * 0.5,
                estimated_timeline * 0.2,
                estimated_timeline * 0.1,
            ],
        }

        # Clear session after answer
        project_sessions.pop(user_id)

        return jsonify({"reply": reply, "chart_data": chart_data})

    except Exception as e:
        print("Error:", e)
        return jsonify({"reply": "⚠️ Something went wrong.", "chart_data": {}})

if __name__ == "__main__":
    app.run(debug=True)
