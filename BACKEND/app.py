"""
Fraud Detection System Backend
Flask-based REST API with Database Integration
Multi-layer fraud detection with explainability and persistence
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from models import db, Transaction, FraudAlert, SystemLog
import os
from datetime import datetime
import uuid
from fraud_detection import FraudDetector
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)

# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///fraud_detection.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize Database
db.init_app(app)

# Enable CORS for frontend communication
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Initialize fraud detector
fraud_detector = FraudDetector()

# Create database tables
with app.app_context():
    db.create_all()


# ==================== UTILITY FUNCTIONS ====================

def log_event(event_type, message, level='INFO', event_data=None):
    """Log system event to database"""
    try:
        log_entry = SystemLog(
            event_type=event_type,
            message=message,
            log_level=level,
            event_data=event_data or {}
        )
        db.session.add(log_entry)
        db.session.commit()
    except Exception as e:
        print(f"Error logging event: {str(e)}")

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint to verify backend is running"""
    try:
        # Check database connection
        db.session.execute('SELECT 1')
        db_status = 'healthy'
    except:
        db_status = 'unhealthy'
    
    return jsonify({
        'status': 'healthy',
        'database': db_status,
        'timestamp': datetime.now().isoformat()
    }), 200


@app.route('/api/predict', methods=['POST'])
def predict():
    """
    POST endpoint for fraud detection prediction with database storage
    
    Expected JSON payload:
    {
        "amount": float,
        "location": str,
        "device": str,
        "time": str (HH:MM format),
        "previous_location": str (optional),
        "frequency": int (optional)
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        # Extract transaction data
        transaction = {
            'amount': float(data.get('amount', 0)),
            'location': str(data.get('location', '')),
            'device': str(data.get('device', '')),
            'time': str(data.get('time', '')),
            'previous_location': str(data.get('previous_location', '')),
            'frequency': int(data.get('frequency', 1))
        }
        
        # Validate required fields
        if not transaction['amount'] or not transaction['location'] or not transaction['device']:
            return jsonify({'error': 'Missing required fields: amount, location, device'}), 400
        
        # Get fraud prediction
        prediction = fraud_detector.predict(transaction)
        
        # Generate unique transaction ID
        transaction_id = str(uuid.uuid4())
        
        # Save to database
        tx_record = Transaction(
            transaction_id=transaction_id,
            amount=transaction['amount'],
            location=transaction['location'],
            device=transaction['device'],
            time=transaction['time'],
            previous_location=transaction['previous_location'],
            frequency=transaction['frequency'],
            is_fraud=prediction['is_fraud'],
            risk_score=prediction['risk_score'],
            factors=prediction['factors']
        )
        
        db.session.add(tx_record)
        
        # Create fraud alert if fraud detected
        if prediction['is_fraud']:
            alert_level = min(5, int(prediction['risk_score'] * 5))
            alert = FraudAlert(
                transaction_id=transaction_id,
                alert_type='high_risk',
                alert_level=alert_level,
                message=f"Fraud detected: Risk score {prediction['risk_score']:.2%}"
            )
            db.session.add(alert)
        
        db.session.commit()
        
        log_event('PREDICTION', f"Fraud prediction: {transaction_id}", event_data={'is_fraud': prediction['is_fraud'], 'risk_score': prediction['risk_score']})
        
        return jsonify({
            'transaction_id': transaction_id,
            'is_fraud': prediction['is_fraud'],
            'risk_score': round(prediction['risk_score'], 3),
            'factors': prediction['factors']
        }), 200
    
    except ValueError as e:
        log_event('ERROR', f"Validation error: {str(e)}", level='ERROR')
        return jsonify({'error': f'Invalid input data: {str(e)}'}), 400
    except Exception as e:
        log_event('ERROR', f"Prediction error: {str(e)}", level='ERROR')
        print(f"Error in predict endpoint: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


@app.route('/api/explain', methods=['POST'])
def explain():
    """POST endpoint for detailed fraud detection explanation"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        # Extract transaction data
        transaction = {
            'amount': float(data.get('amount', 0)),
            'location': str(data.get('location', '')),
            'device': str(data.get('device', '')),
            'time': str(data.get('time', '')),
            'previous_location': str(data.get('previous_location', '')),
            'frequency': int(data.get('frequency', 1))
        }
        
        # Get detailed explanation
        explanation = fraud_detector.explain(transaction)
        
        # Generate unique transaction ID
        transaction_id = str(uuid.uuid4())
        
        # Save to database with explanation
        tx_record = Transaction(
            transaction_id=transaction_id,
            amount=transaction['amount'],
            location=transaction['location'],
            device=transaction['device'],
            time=transaction['time'],
            previous_location=transaction['previous_location'],
            frequency=transaction['frequency'],
            is_fraud=explanation['is_fraud'],
            risk_score=explanation['risk_score'],
            factors=explanation['factors'],
            detailed_explanation=explanation.get('detailed_explanation', ''),
            rule_analysis=explanation.get('rule_analysis', {})
        )
        
        db.session.add(tx_record)
        
        # Create fraud alert if fraud detected
        if explanation['is_fraud']:
            alert_level = min(5, int(explanation['risk_score'] * 5))
            alert = FraudAlert(
                transaction_id=transaction_id,
                alert_type='high_risk',
                alert_level=alert_level,
                message=f"Fraud detected: Risk score {explanation['risk_score']:.2%}"
            )
            db.session.add(alert)
        
        db.session.commit()
        
        return jsonify({
            'transaction_id': transaction_id,
            **explanation
        }), 200
    
    except ValueError as e:
        return jsonify({'error': f'Invalid input data: {str(e)}'}), 400
    except Exception as e:
        print(f"Error in explain endpoint: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


@app.route('/api/batch-predict', methods=['POST'])
def batch_predict():
    """POST endpoint for batch predictions with database storage"""
    try:
        data = request.get_json()
        
        if not data or 'transactions' not in data:
            return jsonify({'error': 'Invalid request format'}), 400
        
        results = []
        transaction_ids = []
        
        for transaction_data in data['transactions']:
            transaction = {
                'amount': float(transaction_data.get('amount', 0)),
                'location': str(transaction_data.get('location', '')),
                'device': str(transaction_data.get('device', '')),
                'time': str(transaction_data.get('time', '')),
                'previous_location': str(transaction_data.get('previous_location', '')),
                'frequency': int(transaction_data.get('frequency', 1))
            }
            
            prediction = fraud_detector.predict(transaction)
            
            # Generate unique transaction ID
            transaction_id = str(uuid.uuid4())
            transaction_ids.append(transaction_id)
            
            # Save to database
            tx_record = Transaction(
                transaction_id=transaction_id,
                amount=transaction['amount'],
                location=transaction['location'],
                device=transaction['device'],
                time=transaction['time'],
                previous_location=transaction['previous_location'],
                frequency=transaction['frequency'],
                is_fraud=prediction['is_fraud'],
                risk_score=prediction['risk_score'],
                factors=prediction['factors']
            )
            db.session.add(tx_record)
            
            results.append({
                'transaction_id': transaction_id,
                'is_fraud': prediction['is_fraud'],
                'risk_score': round(prediction['risk_score'], 3),
                'factors': prediction['factors']
            })
        
        db.session.commit()
        
        return jsonify({
            'count': len(results),
            'results': results
        }), 200
    
    except ValueError as e:
        return jsonify({'error': f'Invalid input data: {str(e)}'}), 400
    except Exception as e:
        print(f"Error in batch_predict: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


@app.route('/api/config', methods=['GET'])
def get_config():
    """GET endpoint to retrieve system configuration"""
    return jsonify({
        'fraud_threshold': 0.65,
        'version': '2.0',
        'database_enabled': True,
        'features': ['fraud_detection', 'explainability', 'database_storage', 'batch_processing', 'transaction_history', 'analytics']
    }), 200


@app.route('/api/transaction-history', methods=['GET'])
def get_transaction_history():
    """
    GET endpoint to retrieve transaction history from database
    
    Query parameters:
    - limit: Number of records (default: 50)
    - offset: Pagination offset (default: 0)
    - is_fraud: Filter by fraud status (optional)
    """
    try:
        limit = int(request.args.get('limit', 50))
        offset = int(request.args.get('offset', 0))
        is_fraud = request.args.get('is_fraud', None)
        
        query = Transaction.query
        
        # Filter by fraud status if provided
        if is_fraud is not None:
            is_fraud_bool = is_fraud.lower() == 'true'
            query = query.filter_by(is_fraud=is_fraud_bool)
        
        # Get total count
        total = query.count()
        
        # Get paginated results
        transactions = query.order_by(Transaction.created_at.desc()).limit(limit).offset(offset).all()
        
        return jsonify({
            'total': total,
            'limit': limit,
            'offset': offset,
            'transactions': [tx.to_dict() for tx in transactions]
        }), 200
    
    except Exception as e:
        print(f"Error in get_transaction_history: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


@app.route('/api/transaction/<transaction_id>', methods=['GET'])
def get_transaction(transaction_id):
    """GET endpoint to retrieve a specific transaction by ID"""
    try:
        transaction = Transaction.query.filter_by(transaction_id=transaction_id).first()
        
        if not transaction:
            return jsonify({'error': 'Transaction not found'}), 404
        
        return jsonify(transaction.to_dict()), 200
    
    except Exception as e:
        print(f"Error in get_transaction: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


@app.route('/api/fraud-alerts', methods=['GET'])
def get_fraud_alerts():
    """
    GET endpoint to retrieve fraud alerts
    
    Query parameters:
    - limit: Number of records (default: 50)
    - is_resolved: Filter by resolution status (optional)
    """
    try:
        limit = int(request.args.get('limit', 50))
        is_resolved = request.args.get('is_resolved', None)
        
        query = FraudAlert.query
        
        if is_resolved is not None:
            is_resolved_bool = is_resolved.lower() == 'true'
            query = query.filter_by(is_resolved=is_resolved_bool)
        
        alerts = query.order_by(FraudAlert.created_at.desc()).limit(limit).all()
        
        return jsonify({
            'alerts': [alert.to_dict() for alert in alerts]
        }), 200
    
    except Exception as e:
        print(f"Error in get_fraud_alerts: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """GET endpoint to retrieve fraud detection statistics"""
    try:
        total_transactions = Transaction.query.count()
        fraud_transactions = Transaction.query.filter_by(is_fraud=True).count()
        legitimate_transactions = total_transactions - fraud_transactions
        
        avg_risk_score = db.session.query(db.func.avg(Transaction.risk_score)).scalar() or 0
        max_risk_score = db.session.query(db.func.max(Transaction.risk_score)).scalar() or 0
        
        # Fraud by location
        fraud_by_location = db.session.query(
            Transaction.location,
            db.func.count(Transaction.id).label('count'),
            db.func.sum(db.cast(Transaction.is_fraud, db.Integer)).label('fraud_count')
        ).group_by(Transaction.location).all()
        
        # Fraud by device
        fraud_by_device = db.session.query(
            Transaction.device,
            db.func.count(Transaction.id).label('count'),
            db.func.sum(db.cast(Transaction.is_fraud, db.Integer)).label('fraud_count')
        ).group_by(Transaction.device).all()
        
        return jsonify({
            'total_transactions': total_transactions,
            'fraud_transactions': fraud_transactions,
            'legitimate_transactions': legitimate_transactions,
            'fraud_rate': round(fraud_transactions / total_transactions * 100, 2) if total_transactions > 0 else 0,
            'average_risk_score': round(avg_risk_score, 3),
            'max_risk_score': round(max_risk_score, 3),
            'fraud_by_location': [
                {'location': loc, 'total': count, 'fraud': fraud_count or 0}
                for loc, count, fraud_count in fraud_by_location
            ],
            'fraud_by_device': [
                {'device': dev, 'total': count, 'fraud': fraud_count or 0}
                for dev, count, fraud_count in fraud_by_device
            ]
        }), 200
    
    except Exception as e:
        print(f"Error in get_statistics: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error'}), 500


# ==================== MAIN ====================

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("Database tables created")
    
    port = int(os.getenv('FLASK_PORT', 5000))
    host = os.getenv('FLASK_HOST', '0.0.0.0')
    debug = os.getenv('FLASK_DEBUG', True)
    
    print(f"Starting Fraud Detection Backend on {host}:{port}")
    print(f"Database: {app.config['SQLALCHEMY_DATABASE_URI']}")
    print("Debug mode:", debug)
    print("CORS enabled for frontend communication")
    
    app.run(host=host, port=port, debug=debug)
