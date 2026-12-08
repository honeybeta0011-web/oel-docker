import time

import mysql.connector
from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

DB_CONFIG = {
    "host": "db",
    "user": "root",
    "database": "tasks_db",
}
DB_PASSWORD_FILE = "/run/secrets/db_password"


def get_db_connection():
    with open(DB_PASSWORD_FILE, encoding="utf-8") as password_file:
        password = password_file.read().strip()
    return mysql.connector.connect(**DB_CONFIG, password=password)


def initialize_database():
    for attempt in range(30):
        connection = None
        try:
            connection = get_db_connection()
            cursor = connection.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    description TEXT
                )
                """
            )
            connection.commit()
            cursor.close()
            return
        except mysql.connector.Error:
            if attempt == 29:
                raise
            time.sleep(2)
        finally:
            if connection is not None and connection.is_connected():
                connection.close()


@app.get("/tasks")
def list_tasks():
    connection = get_db_connection()
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT id, name, description FROM tasks ORDER BY id")
        tasks = cursor.fetchall()
        cursor.close()
        return jsonify(tasks)
    finally:
        connection.close()


@app.post("/tasks")
def create_task():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("name"), str):
        return jsonify({"error": "A task name is required"}), 400

    name = data["name"].strip()
    if not name:
        return jsonify({"error": "A task name is required"}), 400
    description = data.get("description", "")
    if not isinstance(description, str):
        return jsonify({"error": "Description must be a string"}), 400

    connection = get_db_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO tasks (name, description) VALUES (%s, %s)",
            (name, description),
        )
        connection.commit()
        task_id = cursor.lastrowid
        cursor.close()
        return jsonify(
            {"id": task_id, "name": name, "description": description}
        ), 201
    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
    app.run(host="0.0.0.0", port=5000)
