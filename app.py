import os
from flask import Flask, render_template, jsonify, request
from simulation import TheatreSimulator

app = Flask(__name__)

# Глобальный экземпляр симулятора
sim = TheatreSimulator(scenario="normal")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/state', methods=['GET'])
def get_state():
    return jsonify(sim.get_full_state())

@app.route('/api/step', methods=['POST'])
def step():
    new_state = sim.step()
    return jsonify(new_state)

@app.route('/api/reset', methods=['POST'])
def reset():
    global sim
    data = request.get_json(silent=True) or {}
    scenario = data.get('scenario', 'normal')
    sim = TheatreSimulator(scenario=scenario)
    return jsonify(sim.get_full_state())

@app.route('/api/trigger_crisis', methods=['POST'])
def trigger_crisis():
    data = request.get_json(silent=True) or {}
    crisis_type = data.get('type', 'actor')
    sim.trigger_crisis(crisis_type)
    return jsonify(sim.get_full_state())

@app.route('/api/resolve_crisis', methods=['POST'])
def resolve_crisis():
    data = request.get_json(silent=True) or {}
    crisis_type = data.get('type', 'actor')
    sim.resolve_crisis(crisis_type)
    return jsonify(sim.get_full_state())

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
