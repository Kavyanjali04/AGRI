from flask import Flask, request, jsonify
from flask_cors import CORS
from data import AgriDataProcessor
from datetime import datetime

app = Flask(__name__)
CORS(app)

processor = AgriDataProcessor()

def serialize_claim(claim):
    return {
        'statement': claim.statement,
        'confidence': claim.confidence,
        'sources': [{
            'dataset_id': source.dataset_id,
            'dataset_name': source.dataset_name,
            'ministry': source.ministry,
            'last_updated': source.last_updated,
            'license': source.license,
            'access_url': source.access_url
        } for source in claim.sources],
        'derivation_method': claim.derivation_method
    }

@app.route('/api/query', methods=['POST'])
def handle_query():
    try:
        data = request.get_json()
        query = data.get('query', '').strip()
        
        if not query:
            return jsonify({'status': 'error', 'answer': 'Please provide a query.'})
        
        answer, claims, confidence = processor.process_query(query)
        serialized_claims = [serialize_claim(claim) for claim in claims]
        
        return jsonify({
            'status': 'success',
            'answer': answer,
            'claims': serialized_claims,
            'overall_confidence': confidence,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({'status': 'error', 'answer': f'Error: {str(e)}'})

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'service': 'Agri-Climate Q&A System'})

if __name__ == '__main__':
    print("🌾 Agri-Climate Assistant Starting...")
    print("📍 http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)