from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity
from bson import ObjectId
import os
from datetime import datetime

from database import users, quizzes, performance_logs
from auth import hash_password, check_password, create_token
from ml_engine import ml_engine
from ai_explainer import generate_explanation

app = Flask(__name__)
CORS(app)

app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET", "super-secret-key")
jwt = JWTManager(app)

# --- Auth Routes ---
@app.route("/auth/signup", methods=["POST"])
def signup():
    data = request.json
    if users.find_one({"email": data["email"]}):
        return jsonify({"msg": "User already exists"}), 400
    
    user_id = users.insert_one({
        "name": data["name"],
        "email": data["email"],
        "password": hash_password(data["password"]),
        "goals": data.get("goals", []),
        "performance": {} # topic -> mastery
    }).inserted_id
    
    return jsonify({"token": create_token(user_id)}), 201

@app.route("/auth/login", methods=["POST"])
def login():
    data = request.json
    user = users.find_one({"email": data["email"]})
    if user and check_password(data["password"], user["password"]):
        return jsonify({"token": create_token(user["_id"])}), 200
    return jsonify({"msg": "Invalid credentials"}), 401

# --- Quiz Routes ---
@app.route("/quiz/generate", methods=["GET"])
@jwt_required()
def generate_quiz():
    topic = request.args.get("topic", "General")
    difficulty = request.args.get("difficulty", "Medium")
    
    # In a real app, fetch from DB. Here we return sample questions.
    sample_questions = [
        {
            "id": "1",
            "question": f"What is a core concept of {topic}?",
            "options": ["Option A", "Option B", "Option C", "Option D"],
            "correct": "Option A",
            "difficulty": difficulty
        },
        {
            "id": "2",
            "question": f"Advanced {topic} question?",
            "options": ["Yes", "No", "Maybe", "None"],
            "correct": "Yes",
            "difficulty": difficulty
        }
    ]
    return jsonify(sample_questions)

@app.route("/quiz/submit", methods=["POST"])
@jwt_required()
def submit_quiz():
    user_id = get_jwt_identity()
    data = request.json # {topic, answers: [{q_id, answer, correct, time_taken}]}
    
    total_q = len(data["answers"])
    correct_count = sum(1 for a in data["answers"] if a["answer"] == a["correct"])
    accuracy = correct_count / total_q
    avg_time = sum(a["time_taken"] for a in data["answers"]) / total_q
    score = accuracy * 100
    
    # ML Inference
    mastery = ml_engine.predict_mastery(accuracy, avg_time, score)
    
    # Update User Profile
    users.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": {f"performance.{data['topic']}": mastery}}
    )
    
    # Log performance
    performance_logs.insert_one({
        "user_id": ObjectId(user_id),
        "topic": data["topic"],
        "accuracy": accuracy,
        "time_taken": avg_time,
        "score": score,
        "mastery": mastery,
        "timestamp": datetime.utcnow()
    })
    
    return jsonify({
        "score": score,
        "mastery": mastery,
        "recommendation": ml_engine.recommend_next_topic({data["topic"]: mastery})
    })

@app.route("/quiz/explain", methods=["POST"])
@jwt_required()
def explain_error():
    data = request.json # {question, user_answer, correct_answer, level}
    explanation = generate_explanation(
        data["question"], 
        data["user_answer"], 
        data["correct_answer"], 
        data.get("level", "simple")
    )
    return jsonify({"explanation": explanation})

# --- Analytics Routes ---
@app.route("/analytics/dashboard", methods=["GET"])
@jwt_required()
def get_dashboard():
    user_id = get_jwt_identity()
    logs = list(performance_logs.find({"user_id": ObjectId(user_id)}).sort("timestamp", 1))
    
    # Format for charts
    chart_data = []
    for log in logs:
        chart_data.append({
            "name": log["timestamp"].strftime("%Y-%m-%d"),
            "score": log["score"],
            "accuracy": log["accuracy"] * 100
        })
    
    user = users.find_one({"_id": ObjectId(user_id)})
    
    return jsonify({
        "performance_history": chart_data,
        "topic_mastery": user.get("performance", {}),
        "total_quizzes": len(logs)
    })

if __name__ == "__main__":
    app.run(debug=True, port=5000)
