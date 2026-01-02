"""
Flask API Server for Autonomous Agent
"""

from flask import Flask, request, jsonify, send_from_directory, session
from flask_cors import CORS
import os
from dotenv import load_dotenv
from agent import AutonomousAgent
from storage_manager import StorageManager
import secrets

load_dotenv()

app = Flask(__name__, static_folder='../frontend', static_url_path='')
app.secret_key = secrets.token_hex(16)
CORS(app, supports_credentials=True)

# Initialize storage
storage = StorageManager(
    bucket_name=os.getenv('GCS_BUCKET_NAME', 'autonomous-agent-storage'),
    use_local=os.getenv('USE_LOCAL_STORAGE', 'true').lower() == 'true'
)

# Agent instances per session
agents = {}

def get_agent(session_id: str) -> AutonomousAgent:
    """Get or create agent for session"""
    if session_id not in agents:
        agents[session_id] = AutonomousAgent(
            api_key=os.getenv('GEMINI_API_KEY'),
            storage_manager=storage
        )
    return agents[session_id]


@app.route('/')
def index():
    """Serve main page"""
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'agent_initialized': True
    })


@app.route('/api/chat', methods=['POST'])
def chat():
    """Process chat message"""
    try:
        # Get or create session
        if 'session_id' not in session:
            session['session_id'] = secrets.token_hex(8)
        
        session_id = session['session_id']
        agent = get_agent(session_id)
        
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({'error': 'Missing message'}), 400
        
        message = data['message'].strip()
        
        if not message:
            return jsonify({'error': 'Empty message'}), 400
        
        # Process message
        response = agent.process_message(message)
        
        return jsonify(response), 200
        
    except Exception as e:
        print(f"Chat error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/memory', methods=['GET'])
def get_memory():
    """Get conversation memory"""
    try:
        if 'session_id' not in session:
            return jsonify({'history': [], 'context': {}})
        
        session_id = session['session_id']
        agent = get_agent(session_id)
        
        memory_state = agent.get_memory_state()
        
        return jsonify(memory_state), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/clear', methods=['POST'])
def clear_session():
    """Clear current session"""
    try:
        if 'session_id' in session:
            session_id = session['session_id']
            if session_id in agents:
                agents[session_id].memory.clear_session()
        
        return jsonify({'status': 'cleared'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get storage statistics"""
    try:
        stats = storage.get_statistics()
        return jsonify(stats), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    port = int(os.getenv('PORT', 8000))
    print(f"🚀 Starting server on port {port}...")
    app.run(host='0.0.0.0', port=port, debug=True)
