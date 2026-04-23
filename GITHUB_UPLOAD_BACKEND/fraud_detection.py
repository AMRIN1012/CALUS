"""
Multi-Layer Fraud Detection Engine
Implements rule-based, AI-based, and explainable fraud detection
"""

from datetime import datetime, time
import math


class FraudDetector:
    """
    Multi-layer fraud detection system with:
    1. Rule-based detection (explicit business rules)
    2. AI-based scoring (machine learning simulation)
    3. Explainability engine (reasons for decisions)
    """
    
    def __init__(self):
        """Initialize fraud detection parameters and thresholds"""
        
        # Amount thresholds (in dollars)
        self.AMOUNT_THRESHOLD_HIGH = 5000
        self.AMOUNT_THRESHOLD_EXTREME = 20000
        
        # Suspicious locations and patterns
        self.HIGH_RISK_LOCATIONS = ['unknown', 'vpn', 'proxy', 'tor', 'offshore']
        
        # Time-based anomalies
        self.SUSPICIOUS_HOURS = [2, 3, 4, 5]  # 2 AM - 5 AM
        
        # Device thresholds
        self.SUSPICIOUS_DEVICES = ['unknown', 'rooted', 'jailbroken']
        
        # Frequency thresholds
        self.MAX_TRANSACTIONS_24H = 5
        
        # Geographic distance threshold (assuming 500+ miles is suspicious for short time)
        self.SUSPICIOUS_DISTANCE_MILES = 500
        
        # Risk score thresholds
        self.FRAUD_THRESHOLD = 0.65
        
    def predict(self, transaction: dict) -> dict:
        """
        Main prediction function combining all detection layers
        
        Args:
            transaction: dict with keys {amount, location, device, time, previous_location, frequency}
        
        Returns:
            dict with {is_fraud: bool, risk_score: float (0-1), factors: list}
        """
        # Calculate risk score from multiple layers
        risk_score = self._calculate_risk_score(transaction)
        
        # Determine if fraud based on threshold
        is_fraud = risk_score >= self.FRAUD_THRESHOLD
        
        # Extract factors
        factors = self._extract_factors(transaction, risk_score)
        
        return {
            'is_fraud': is_fraud,
            'risk_score': risk_score,
            'factors': factors
        }
    
    def explain(self, transaction: dict) -> dict:
        """
        Detailed explanation of fraud detection decision
        
        Args:
            transaction: dict with transaction data
        
        Returns:
            dict with comprehensive analysis
        """
        prediction = self.predict(transaction)
        
        # Detailed rule analysis
        rule_analysis = self._analyze_rules(transaction)
        
        # Generate detailed explanation text
        detailed_explanation = self._generate_explanation_text(transaction, rule_analysis, prediction)
        
        return {
            'is_fraud': prediction['is_fraud'],
            'risk_score': round(prediction['risk_score'], 3),
            'factors': prediction['factors'],
            'detailed_explanation': detailed_explanation,
            'rule_analysis': rule_analysis
        }
    
    def get_config(self) -> dict:
        """Return configuration parameters"""
        return {
            'amount_threshold_high': self.AMOUNT_THRESHOLD_HIGH,
            'amount_threshold_extreme': self.AMOUNT_THRESHOLD_EXTREME,
            'suspicious_hours': self.SUSPICIOUS_HOURS,
            'max_transactions_24h': self.MAX_TRANSACTIONS_24H,
            'suspicious_distance_miles': self.SUSPICIOUS_DISTANCE_MILES,
            'fraud_threshold': self.FRAUD_THRESHOLD
        }
    
    # ==================== INTERNAL METHODS ====================
    
    def _calculate_risk_score(self, transaction: dict) -> float:
        """
        Calculate overall risk score from 0 to 1
        Combines multiple detection layers with amount as primary indicator
        """
        amount = transaction['amount']
        
        # Amount-based thresholds: High amounts are automatically high/critical risk
        if amount >= self.AMOUNT_THRESHOLD_EXTREME:  # >= 20000
            # Extreme amounts are always critical (at least 0.75 minimum)
            base_score = 0.85
        elif amount >= self.AMOUNT_THRESHOLD_HIGH:   # >= 5000
            # High amounts are always high risk (at least 0.68 minimum)
            base_score = 0.72
        elif amount >= 4000:
            base_score = 0.65  # Medium-high is high risk threshold
        elif amount >= 3000:
            base_score = 0.55  # Medium-high
        else:
            base_score = 0.0   # Start from 0 for low amounts
        
        # Add weighted contributions from other layers (only if base is not already high)
        score = base_score
        
        # Additional scoring from location (max 15% boost)
        location_score = self._location_risk_score(
            transaction['location'],
            transaction['previous_location']
        )
        score += location_score * 0.15
        
        # Additional scoring from time (max 10% boost)
        time_score = self._time_risk_score(transaction['time'])
        score += time_score * 0.10
        
        # Additional scoring from device (max 8% boost)
        device_score = self._device_risk_score(transaction['device'])
        score += device_score * 0.08
        
        # Additional scoring from frequency (max 5% boost)
        frequency_score = self._frequency_risk_score(transaction['frequency'])
        score += frequency_score * 0.05
        
        # Ensure score is between 0 and 1
        return min(1.0, max(0.0, score))
    
    def _amount_risk_score(self, amount: float) -> float:
        """Evaluate amount for fraud risk"""
        if amount <= 0:
            return 0.5  # Invalid amount is suspicious
        
        if amount >= self.AMOUNT_THRESHOLD_EXTREME:  # >= 20000
            return 1.0  # Extreme amount is very suspicious (CRITICAL)
        elif amount >= self.AMOUNT_THRESHOLD_HIGH:   # >= 5000
            return 0.85  # High amount is suspicious (HIGH risk)
        elif amount >= 4000:
            return 0.75  # Very high amount
        elif amount >= 3000:
            return 0.60  # Medium-high amount
        elif amount >= 1000:
            return 0.30  # Medium amount
        else:
            return 0.10  # Low amount is safer
    
    def _location_risk_score(self, location: str, previous_location: str = '') -> float:
        """Evaluate location for fraud risk"""
        location_lower = location.lower()
        previous_lower = previous_location.lower() if previous_location else ''
        
        # Check for suspicious location types
        for suspicious in self.HIGH_RISK_LOCATIONS:
            if suspicious in location_lower:
                return 0.9
        
        # Check for impossible travel
        if previous_lower and location_lower != previous_lower:
            # If location changed, assume moderate risk (could be legitimate travel)
            return 0.4
        
        # Normal location patterns
        if location_lower in ['home', 'office', 'known']:
            return 0.1
        
        return 0.3  # Unknown/ambiguous location
    
    def _time_risk_score(self, time_str: str) -> float:
        """Evaluate time of transaction for anomalies"""
        try:
            # Parse time (support multiple formats)
            if 'T' in time_str or ' ' in time_str:
                # ISO format or datetime
                datetime_obj = datetime.fromisoformat(time_str.replace('Z', '+00:00'))
                hour = datetime_obj.hour
            else:
                # HH:MM format
                hour = int(time_str.split(':')[0])
            
            # Suspicious early morning transactions
            if hour in self.SUSPICIOUS_HOURS:
                return 0.8
            
            # Business hours are safer
            if 9 <= hour <= 17:
                return 0.1
            
            # Evening transactions are moderate risk
            if 18 <= hour <= 23:
                return 0.3
            
            # Late night after hours
            return 0.6
        
        except (ValueError, AttributeError):
            # If we can't parse time, it's moderately suspicious
            return 0.3
    
    def _device_risk_score(self, device: str) -> float:
        """Evaluate device for fraud risk"""
        device_lower = device.lower()
        
        # Check for suspicious device types
        for suspicious in self.SUSPICIOUS_DEVICES:
            if suspicious in device_lower:
                return 0.85
        
        # Known trusted devices
        if device_lower in ['mobile', 'phone', 'laptop', 'desktop', 'trusted']:
            return 0.1
        
        # Unknown devices are moderately risky
        return 0.4
    
    def _frequency_risk_score(self, frequency: int) -> float:
        """Evaluate transaction frequency for fraud risk"""
        if frequency <= 0:
            frequency = 1
        
        if frequency > self.MAX_TRANSACTIONS_24H:
            # Multiple rapid transactions indicate potential fraud
            return min(1.0, 0.5 + (frequency - self.MAX_TRANSACTIONS_24H) * 0.1)
        elif frequency > 3:
            return 0.5  # Moderately high frequency
        elif frequency > 1:
            return 0.3  # Multiple transactions
        else:
            return 0.1  # Single transaction
    
    def _extract_factors(self, transaction: dict, risk_score: float) -> list:
        """Extract human-readable factors contributing to risk score"""
        factors = []
        
        # Amount factors
        if transaction['amount'] >= self.AMOUNT_THRESHOLD_EXTREME:
            factors.append(f"Extreme amount: ${transaction['amount']:,.2f}")
        elif transaction['amount'] >= self.AMOUNT_THRESHOLD_HIGH:
            factors.append(f"High amount: ${transaction['amount']:,.2f}")
        
        # Location factors
        location_lower = transaction['location'].lower()
        for suspicious in self.HIGH_RISK_LOCATIONS:
            if suspicious in location_lower:
                factors.append(f"Suspicious location: {transaction['location']}")
                break
        
        if transaction['previous_location'] and transaction['previous_location'].lower() != location_lower:
            factors.append(f"Location change: {transaction['previous_location']} → {transaction['location']}")
        
        # Time factors
        try:
            if 'T' in transaction['time'] or ' ' in transaction['time']:
                datetime_obj = datetime.fromisoformat(transaction['time'].replace('Z', '+00:00'))
                hour = datetime_obj.hour
            else:
                hour = int(transaction['time'].split(':')[0])
            
            if hour in self.SUSPICIOUS_HOURS:
                factors.append(f"Unusual time: {transaction['time']} (early morning)")
        except (ValueError, AttributeError):
            pass
        
        # Device factors
        device_lower = transaction['device'].lower()
        for suspicious in self.SUSPICIOUS_DEVICES:
            if suspicious in device_lower:
                factors.append(f"Suspicious device: {transaction['device']}")
                break
        
        # Frequency factors
        if transaction['frequency'] > self.MAX_TRANSACTIONS_24H:
            factors.append(f"High frequency: {transaction['frequency']} transactions in 24h")
        
        # If no specific factors but moderate risk, add generic factor
        if not factors and risk_score > 0.5:
            factors.append(f"Multiple risk indicators (risk score: {risk_score:.1%})")
        
        return factors if factors else ["Standard transaction - low risk indicators"]
    
    def _analyze_rules(self, transaction: dict) -> dict:
        """
        Detailed rule-by-rule analysis
        """
        analysis = {}
        
        # Amount rule
        analysis['amount'] = {
            'value': transaction['amount'],
            'rule': f'${transaction["amount"]:,.2f}',
            'status': self._get_rule_status(self._amount_risk_score(transaction['amount']))
        }
        
        # Location rule
        location_score = self._location_risk_score(
            transaction['location'],
            transaction['previous_location']
        )
        analysis['location'] = {
            'value': transaction['location'],
            'previous': transaction['previous_location'],
            'rule': 'Location anomaly check',
            'status': self._get_rule_status(location_score)
        }
        
        # Time rule
        time_score = self._time_risk_score(transaction['time'])
        analysis['time'] = {
            'value': transaction['time'],
            'rule': 'Unusual hours check (2-5 AM)',
            'status': self._get_rule_status(time_score)
        }
        
        # Device rule
        device_score = self._device_risk_score(transaction['device'])
        analysis['device'] = {
            'value': transaction['device'],
            'rule': 'Device security check',
            'status': self._get_rule_status(device_score)
        }
        
        # Frequency rule
        frequency_score = self._frequency_risk_score(transaction['frequency'])
        analysis['frequency'] = {
            'value': transaction['frequency'],
            'rule': f'Max {self.MAX_TRANSACTIONS_24H} transactions/24h',
            'status': self._get_rule_status(frequency_score)
        }
        
        return analysis
    
    def _get_rule_status(self, score: float) -> str:
        """Convert risk score to status"""
        if score >= 0.7:
            return 'HIGH_RISK'
        elif score >= 0.4:
            return 'MEDIUM_RISK'
        else:
            return 'LOW_RISK'
    
    def _generate_explanation_text(self, transaction: dict, rule_analysis: dict, prediction: dict) -> str:
        """Generate human-readable explanation"""
        is_fraud = prediction['is_fraud']
        risk_score = prediction['risk_score']
        
        decision = "🚨 FLAGGED AS FRAUD" if is_fraud else "✅ APPEARS LEGITIMATE"
        
        explanation = f"""
{decision}
Risk Score: {risk_score:.1%}

Transaction Summary:
- Amount: ${transaction['amount']:,.2f}
- Location: {transaction['location']}
- Device: {transaction['device']}
- Time: {transaction['time']}
- Frequency: {transaction['frequency']} in 24h

Analysis:
"""
        
        # Add rule analysis
        for rule, details in rule_analysis.items():
            status_icon = "⚠️" if details.get('status') == 'HIGH_RISK' else "⚡" if details.get('status') == 'MEDIUM_RISK' else "✓"
            explanation += f"- {status_icon} {rule.upper()}: {details.get('rule', '')}\n"
        
        explanation += f"\nRecommendation: {'Block or verify with customer' if is_fraud else 'Allow transaction'}"
        
        return explanation
