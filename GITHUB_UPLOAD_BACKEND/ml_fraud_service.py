"""
Upgraded ML-Integrated Fraud Detection Service
Main orchestration layer combining all detection methods
"""

import numpy as np
from datetime import datetime
from typing import Dict, Tuple
import joblib


class MLFraudDetectionService:
    """
    Main fraud detection service orchestrating:
    1. ML Model (XGBoost) - Primary detector
    2. Anomaly Detection (IF + Autoencoder)
    3. Rule-Based Logic
    4. Ensemble aggregation
    """
    
    def __init__(self, model_dir='backend/ml/models'):
        self.xgboost_model = None
        self.scaler = None
        self.load_models(model_dir)
        
        # Weights for ensemble
        self.weights = {
            'ml_score': 0.55,
            'anomaly_score': 0.35,
            'rule_score': 0.10
        }
        
        # Decision thresholds
        self.fraud_threshold = 0.70
        self.medium_risk_threshold = 0.50
        
    def load_models(self, model_dir):
        """Load trained ML models"""
        try:
            self.xgboost_model = joblib.load(f'{model_dir}/xgboost_model.pkl')
            self.scaler = joblib.load(f'{model_dir}/scaler.pkl')
            print("✅ ML models loaded successfully")
        except Exception as e:
            print(f"⚠️  Error loading ML models: {e}")
    
    def ml_score(self, features: np.ndarray) -> float:
        """
        Get fraud probability from XGBoost model
        Returns: confidence score [0-1]
        """
        if self.xgboost_model is None:
            return 0.0
        
        try:
            # Predict probability
            proba = self.xgboost_model.predict_proba(features.reshape(1, -1))[0]
            fraud_probability = proba[1]  # Probability of class 1 (fraud)
            return float(fraud_probability)
        except Exception as e:
            print(f"Error in ML scoring: {e}")
            return 0.0
    
    def ensemble_predict(self, ml_score: float, anomaly_score: float, rule_score: float) -> Tuple[float, str]:
        """
        Ensemble aggregation of all detection layers
        Returns: (final_risk_score, decision)
        """
        final_score = (ml_score * self.weights['ml_score'] + 
                       anomaly_score * self.weights['anomaly_score'] + 
                       rule_score * self.weights['rule_score'])
        
        if final_score >= self.fraud_threshold:
            decision = "FRAUD"
        elif final_score >= self.medium_risk_threshold:
            decision = "MEDIUM_RISK"
        else:
            decision = "LEGITIMATE"
        
        return final_score, decision
    
    def predict(self, features: np.ndarray, anomaly_service=None, 
                rule_service=None, transaction_data: Dict = None) -> Dict:
        """
        Complete prediction combining all layers
        """
        # Layer 1: ML Model
        ml_probability = self.ml_score(features)
        
        # Layer 2: Anomaly Detection
        anomaly_score = 0.0
        if anomaly_service:
            anomaly_result = anomaly_service.ensemble_anomaly_score(features)
            anomaly_score = anomaly_result['ensemble_score']
        
        # Layer 3: Rule-Based
        rule_score = 0.0
        if rule_service and transaction_data:
            rule_result = rule_service.calculate_rule_score(transaction_data)
            rule_score = rule_result['risk_score']
        
        # Ensemble aggregation
        final_score, decision = self.ensemble_predict(ml_probability, anomaly_score, rule_score)
        
        return {
            'ml_score': ml_probability,
            'anomaly_score': anomaly_score,
            'rule_score': rule_score,
            'ensemble_score': final_score,
            'decision': decision,
            'is_fraud': decision in ['FRAUD', 'MEDIUM_RISK']
        }


class RuleBasedFraudEngine:
    """
    Enhanced rule-based detection engine
    Business rules for fraud detection
    """
    
    def __init__(self):
        # Amount thresholds
        self.AMOUNT_THRESHOLD_HIGH = 5000
        self.AMOUNT_THRESHOLD_EXTREME = 20000
        
        # Locations
        self.HIGH_RISK_LOCATIONS = ['Unknown', 'VPN', 'Proxy', 'Tor', 'Offshore']
        self.INTERNATIONAL_LOCATIONS = ['International', 'Overseas']
        
        # Time-based
        self.SUSPICIOUS_HOURS = [2, 3, 4, 5]
        
        # Device
        self.SUSPICIOUS_DEVICES = ['Unknown', 'Rooted', 'Jailbroken']
        
        # Frequency
        self.MAX_TRANSACTIONS_24H = 5
        
        # Geographic
        self.SUSPICIOUS_DISTANCE_MILES = 500
        
    def calculate_rule_score(self, transaction: Dict) -> Dict:
        """
        Calculate risk score based on business rules
        Returns dict with score and triggered rules
        """
        risk_scores = []
        triggered_rules = []
        
        # Rule 1: Amount-based scoring (30% weight in final)
        amount = transaction.get('amount', 0)
        if amount >= self.AMOUNT_THRESHOLD_EXTREME:
            risk_scores.append((0.90, "Extreme amount (>$20,000)"))
            triggered_rules.append("high_amount_extreme")
        elif amount >= self.AMOUNT_THRESHOLD_HIGH:
            risk_scores.append((0.60, "High amount (>$5,000)"))
            triggered_rules.append("high_amount")
        elif amount < 10:
            risk_scores.append((0.20, "Suspiciously low amount"))
            triggered_rules.append("low_amount")
        
        # Rule 2: Location-based scoring (25% weight)
        location = transaction.get('location', '').lower()
        if any(high_risk in location.lower() for high_risk in [l.lower() for l in self.HIGH_RISK_LOCATIONS]):
            risk_scores.append((0.85, f"High-risk location: {location}"))
            triggered_rules.append("high_risk_location")
        elif any(intl in location.lower() for intl in [l.lower() for l in self.INTERNATIONAL_LOCATIONS]):
            risk_scores.append((0.45, "International transaction"))
            triggered_rules.append("international_location")
        
        # Rule 3: Velocity check (20% weight) - previous location
        prev_location = transaction.get('previous_location', '')
        if prev_location and prev_location != location:
            risk_scores.append((0.55, f"Velocity check: {prev_location} → {location}"))
            triggered_rules.append("location_velocity_check")
        
        # Rule 4: Device (15% weight)
        device = transaction.get('device', '').lower()
        if any(susp in device.lower() for susp in [d.lower() for d in self.SUSPICIOUS_DEVICES]):
            risk_scores.append((0.75, f"Suspicious device: {device}"))
            triggered_rules.append("suspicious_device")
        
        # Rule 5: Time-based (10% weight)
        time_str = transaction.get('time', '12:00')
        try:
            hour = int(time_str.split(':')[0])
            if hour in self.SUSPICIOUS_HOURS:
                risk_scores.append((0.65, f"Suspicious hour: {hour}:00"))
                triggered_rules.append("suspicious_time")
        except:
            pass
        
        # Rule 6: Frequency (10% weight)
        frequency = transaction.get('frequency', 1)
        if frequency > self.MAX_TRANSACTIONS_24H:
            risk_scores.append((0.70, f"High frequency: {frequency} in 24h"))
            triggered_rules.append("high_frequency")
        
        # Calculate average risk score
        if risk_scores:
            risk_score = np.mean([score for score, _ in risk_scores])
            # Normalize to [0, 1]
            risk_score = min(risk_score, 1.0)
        else:
            risk_score = 0.0
        
        return {
            'risk_score': float(risk_score),
            'triggered_rules': triggered_rules,
            'rule_details': [{'rule': rule, 'description': desc} 
                           for score, desc, rule in [(s, d, t) for s, d in risk_scores 
                           for t in [_ for _ in [triggered_rules[-1]] if _ in triggered_rules]]],
            'num_rules_triggered': len(triggered_rules)
        }


# Analytics Service for Dashboard
class AnalyticsService:
    """
    Analytics and reporting service
    Generates insights for dashboard
    """
    
    def __init__(self, db_session=None):
        self.db = db_session
    
    def get_dashboard_metrics(self, time_period='today') -> Dict:
        """Get aggregated metrics for dashboard"""
        # In production, query from database
        # This is simulation data
        
        if time_period == 'today':
            return {
                'total_transactions': 15847,
                'fraud_count': 312,
                'fraud_rate': 1.97,
                'avg_risk_score': 0.382,
                'high_risk_count': 453,
                'medium_risk_count': 1240
            }
        elif time_period == 'week':
            return {
                'total_transactions': 98450,
                'fraud_count': 1847,
                'fraud_rate': 1.88,
                'avg_risk_score': 0.375,
                'high_risk_count': 2840,
                'medium_risk_count': 7320
            }
        elif time_period == 'month':
            return {
                'total_transactions': 425680,
                'fraud_count': 7534,
                'fraud_rate': 1.77,
                'avg_risk_score': 0.368,
                'high_risk_count': 12450,
                'medium_risk_count': 28900
            }
    
    def get_fraud_trends(self, days=30) -> list:
        """Get daily fraud trends"""
        trends = []
        for day in range(days):
            fraud_rate = 1.8 + np.random.normal(0, 0.2)
            fraud_rate = max(0, min(fraud_rate, 5))  # Clamp between 0-5%
            
            trends.append({
                'date': f'2026-04-{day+1:02d}' if day < 12 else f'2026-05-{day-11:02d}',
                'transactions': int(15000 + np.random.normal(0, 2000)),
                'fraud_count': int(fraud_rate * 15000 / 100),
                'fraud_rate': round(fraud_rate, 2),
                'avg_risk_score': round(0.35 + np.random.normal(0, 0.05), 3)
            })
        
        return trends
    
    def get_chart_data(self) -> Dict:
        """Get pre-computed chart data"""
        return {
            'fraud_vs_legitimate': {
                'labels': ['Legitimate', 'Fraud'],
                'data': [98.03, 1.97],
                'colors': ['#10b981', '#ef4444']
            },
            'risk_distribution': {
                'bins': ['0-0.2', '0.2-0.4', '0.4-0.6', '0.6-0.8', '0.8-1.0'],
                'frequencies': [24531, 18643, 12784, 5634, 1023]
            },
            'hourly_volume': {
                'hours': [f'{h:02d}:00' for h in range(24)],
                'transactions': [
                    1234, 1456, 1123, 892, 756, 1045, 2134, 3245, 3876, 4123,
                    3987, 3654, 3234, 3456, 3678, 3456, 3234, 3123, 2987, 2654,
                    2345, 1987, 1645, 1456
                ]
            },
            'fraud_by_device': {
                'labels': ['Mobile', 'Desktop', 'Tablet', 'Unknown'],
                'data': [45, 28, 12, 15]
            }
        }
