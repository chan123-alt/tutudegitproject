from flask import Flask, render_template, request, redirect, url_for, jsonify
from pymongo import MongoClient
from dotenv import load_dotenv
from pathlib import Path
import os
import json

app = Flask(__name__)

load_dotenv()

# MongoDB connection
client = MongoClient(
    os.getenv("MONGO_URI"),
    serverSelectionTimeoutMS=5000
)

# db = client["student_db"]
# collection = db["students"]
db = client["TodoDatabase"]
collection = db["todoitems"]


# Route 1: Home page with form
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/submittodoitem', methods=['POST'])
def submit_todo_item():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Send a JSON object"}), 400

    item_name = data.get('itemName')
    item_description = data.get('itemDescription')

    if not isinstance(item_name, str) or not item_name.strip():
        return jsonify({"error": "Item Name is required"}), 400

    if not isinstance(item_description, str) or not item_description.strip():
        return jsonify({"error": "Item Description is required"}), 400

    try:
        collection.insert_one({
            "itemName": item_name.strip(),
            "itemDescription": item_description.strip()
        })

        return jsonify({
            "message": "To-Do Item Submitted Successfully"
        }), 201

    except Exception:
        app.logger.exception("Failed to save To-Do item")
        return jsonify({
            "error": "Unable to save To-Do item"
        }), 500
    
# Route 2: API returning JSON data from file
@app.route('/api')
def api():

    file_path = Path(__file__).parent / 'data.json'

    with open(file_path, 'r', encoding='utf-8') as file:
        data = json.load(file)

    return jsonify(data)

@app.route('/todo', methods=['GET', 'POST'])
def todo():
    if request.method == 'POST':
        item_name = request.form['item_name']
        item_description = request.form['item_description']

        return "To-Do Item Submitted Successfully"

    return render_template('todo.html')

# Route 3: Submit form data to MongoDB
@app.route('/submit', methods=['POST'])
def submit():

    try:
        name = request.form['name']
        email = request.form['email']

        data = {
            "name": name,
            "email": email
        }

        collection.insert_one(data)

        return redirect(url_for('success'))

    except Exception as e:

        return render_template(
            'index.html',
            error=str(e),
            name=request.form.get('name', ''),
            email=request.form.get('email', '')
        ), 500


# Route 4: Success page
@app.route('/success')
def success():

    return render_template('success.html')


if __name__ == '__main__':
    app.run(debug=True, port=5000)