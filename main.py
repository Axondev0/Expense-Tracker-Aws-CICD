from flask import Flask, render_template, request, jsonify
import json
import os
from datetime import datetime

app = Flask(__name__)
DATA_FILE = 'expenses.json'


def load_expenses():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return {"expenses": []}


def save_expenses(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/expenses', methods=['GET'])
def get_expenses():
    data = load_expenses()
    return jsonify(data)


@app.route('/api/expenses', methods=['POST'])
def add_expense():
    data = load_expenses()
    expense = request.json
    expense['date'] = datetime.now().strftime('%Y-%m-%d')
    data['expenses'].append(expense)
    save_expenses(data)
    return jsonify({"status": "success"}), 201


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
