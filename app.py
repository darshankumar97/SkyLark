from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import pandas as pd
from datetime import datetime
from conflict_analyzer import ConflictAnalyzer
from coordinator_engine import CoordinatorEngine
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

pilots_df = None
drones_df = None
missions_df = None
conflict_analyzer = None
coordinator_engine = None

def load_data():
    global pilots_df, drones_df, missions_df, conflict_analyzer, coordinator_engine
    try:
        pilots_df = pd.read_csv('pilot_roster.csv')
        drones_df = pd.read_csv('drone_fleet.csv')
        missions_df = pd.read_csv('missions.csv')
        conflict_analyzer = ConflictAnalyzer(pilots_df, drones_df, missions_df)
        coordinator_engine = CoordinatorEngine(pilots_df, drones_df, missions_df)
        print("Data loaded successfully")
    except Exception as e:
        print(f"Error loading CSV: {e}")

class DroneCoordinator:
    def __init__(self, pilots, drones, missions):
        self.pilots = pilots
        self.drones = drones
        self.missions = missions

    def detect_conflicts(self):
        if not conflict_analyzer:
            return []
        return conflict_analyzer.get_comprehensive_conflict_report()

    def get_available_pilots(self, skill=None, location=None, cert=None):
        available = self.pilots[self.pilots['status'].str.lower() == 'available']
        
        if skill:
            available = available[available['skills'].str.contains(skill, case=False, na=False)]
        if location:
            available = available[available['location'] == location]
        if cert:
            available = available[available['certifications'].str.contains(cert, case=False, na=False)]
        
        return available

    def get_available_drones(self, capability=None, location=None):
        available = self.drones[self.drones['status'].str.lower() == 'available']
        
        if capability:
            available = available[available['capabilities'].str.contains(capability, case=False, na=False)]
        if location:
            available = available[available['location'] == location]
        
        return available

load_data()
coordinator = DroneCoordinator(pilots_df, drones_df, missions_df)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/test-api', methods=['GET'])
def test_api():
    try:
        if coordinator_engine is None:
            return jsonify({'status': 'error', 'message': 'Coordinator engine not initialized'}), 500
        
        test_response = coordinator_engine.process_query("who is available?")
        return jsonify({
            'status': 'success',
            'message': 'Coordinator Engine is working!',
            'response': test_response,
            'engine_type': 'rule-based-local'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Engine test failed: {str(e)}',
            'engine_type': 'rule-based-local'
        }), 500

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    user_message = data.get('message', '')
    
    if not user_message:
        return jsonify({'error': 'No message provided'}), 400
    
    if coordinator_engine is None:
        return jsonify({'error': 'Coordinator engine not initialized'}), 500
    
    try:
        conflict_report = coordinator.detect_conflicts()
        response_text = coordinator_engine.process_query(user_message, conflict_report)
        
        return jsonify({
            'response': response_text,
            'conflicts': conflict_report if isinstance(conflict_report, dict) else {},
            'timestamp': datetime.now().isoformat(),
            'engine': 'Rule-Based Coordinator Engine'
        })
            
    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/api/available-pilots', methods=['GET'])
def available_pilots():
    skill = request.args.get('skill')
    location = request.args.get('location')
    cert = request.args.get('cert')
    
    pilots = coordinator.get_available_pilots(skill, location, cert)
    return jsonify(pilots.to_dict('records'))

@app.route('/api/available-drones', methods=['GET'])
def available_drones():
    capability = request.args.get('capability')
    location = request.args.get('location')
    
    drones = coordinator.get_available_drones(capability, location)
    return jsonify(drones.to_dict('records'))

@app.route('/api/conflicts', methods=['GET'])
def get_conflicts():
    conflict_report = coordinator.detect_conflicts()
    
    if isinstance(conflict_report, dict):
        conflict_report['affected_pilots'] = list(conflict_report.get('affected_pilots', []))
        conflict_report['affected_drones'] = list(conflict_report.get('affected_drones', []))
        conflict_report['affected_missions'] = list(conflict_report.get('affected_missions', []))
    
    return jsonify(conflict_report if isinstance(conflict_report, dict) else [conflict_report])

@app.route('/api/pilots', methods=['GET'])
def get_pilots():
    return jsonify(pilots_df.to_dict('records'))

@app.route('/api/drones', methods=['GET'])
def get_drones():
    return jsonify(drones_df.to_dict('records'))

@app.route('/api/missions', methods=['GET'])
def get_missions():
    return jsonify(missions_df.to_dict('records'))

@app.route('/api/update-pilot-status', methods=['POST'])
def update_pilot_status():
    data = request.json
    pilot_id = data.get('pilot_id')
    new_status = data.get('status')
    
    global pilots_df
    pilots_df.loc[pilots_df['pilot_id'] == pilot_id, 'status'] = new_status
    pilots_df.to_csv('pilot_roster.csv', index=False)
    
    return jsonify({'success': True, 'message': f'Pilot {pilot_id} status updated to {new_status}'})

@app.route('/api/assign-pilot', methods=['POST'])
def assign_pilot():
    data = request.json
    pilot_id = data.get('pilot_id')
    mission_id = data.get('mission_id')
    
    global pilots_df
    pilots_df.loc[pilots_df['pilot_id'] == pilot_id, 'current_assignment'] = mission_id
    pilots_df.to_csv('pilot_roster.csv', index=False)
    
    return jsonify({'success': True, 'message': f'Pilot {pilot_id} assigned to {mission_id}'})

@app.route('/api/pilot-alternatives', methods=['GET'])
def get_pilot_alternatives():
    mission_id = request.args.get('mission_id')
    exclude_pilot = request.args.get('exclude_pilot')
    
    if not mission_id:
        return jsonify({'error': 'mission_id required'}), 400
    
    if not conflict_analyzer:
        return jsonify({'error': 'Conflict analyzer not initialized'}), 500
    
    alternatives = conflict_analyzer.suggest_alternative_pilots(mission_id, exclude_pilot)
    return jsonify(alternatives)

@app.route('/api/drone-alternatives', methods=['GET'])
def get_drone_alternatives():
    mission_id = request.args.get('mission_id')
    exclude_drone = request.args.get('exclude_drone')
    
    if not mission_id:
        return jsonify({'error': 'mission_id required'}), 400
    
    if not conflict_analyzer:
        return jsonify({'error': 'Conflict analyzer not initialized'}), 500
    
    alternatives = conflict_analyzer.suggest_alternative_drones(mission_id, exclude_drone)
    return jsonify(alternatives)

@app.route('/api/check-compatibility', methods=['POST'])
def check_compatibility():
    data = request.json
    pilot_id = data.get('pilot_id')
    mission_id = data.get('mission_id')
    
    if not conflict_analyzer:
        return jsonify({'error': 'Conflict analyzer not initialized'}), 500
    
    result = {
        'pilot_id': pilot_id,
        'mission_id': mission_id,
        'skill_match': conflict_analyzer.check_pilot_skill_match(pilot_id, mission_id),
        'location_match': conflict_analyzer.check_location_match(pilot_id, mission_id),
        'availability': conflict_analyzer.check_availability(pilot_id, mission_id)
    }
    
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
