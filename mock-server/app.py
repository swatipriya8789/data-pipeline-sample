from flask import Flask, jsonify
import json, os

app = Flask(__name__)
DATA_FILE = os.path.join('data','customers.json')

@app.route('/api/health')
def health():
    return jsonify({"status":"ok"})

@app.route('/api/customers')
def customers():
    with open(DATA_FILE) as f:
        data = json.load(f)
    return jsonify(data)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)