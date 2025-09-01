"""
Real-time Transaction Monitoring System
Monitors incoming transactions and flags suspicious ones in real-time
"""

import pandas as pd
import numpy as np
import time
import threading
import queue
import json
from datetime import datetime, timedelta
import warnings
from src.feature_engineering import FeatureEngineer
from src.models import FraudDetectionModels
import logging

warnings.filterwarnings('ignore')

class TransactionMonitor:
    def __init__(self, model_path_prefix='models/fraud_detection'):
        """Initialize the real-time transaction monitor"""
        self.model_path_prefix = model_path_prefix
        self.feature_engineer = FeatureEngineer()
        self.fraud_models = FraudDetectionModels()
        
        # Load trained models and feature engineering components
        self.load_models_and_features()
        
        # Initialize monitoring components
        self.transaction_queue = queue.Queue()
        self.alert_queue = queue.Queue()
        self.is_monitoring = False
        self.monitoring_thread = None
        
        # Transaction history for feature calculation
        self.transaction_history = pd.DataFrame()
        self.max_history_size = 100000  # Keep last 100k transactions
        
        # Alert thresholds
        self.fraud_threshold = 0.7
        self.high_risk_threshold = 0.5
        
        # Statistics
        self.stats = {
            'total_transactions': 0,
            'flagged_transactions': 0,
            'high_risk_transactions': 0,
            'last_alert_time': None,
            'avg_processing_time': 0
        }
        
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('fraud_monitor.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def load_models_and_features(self):
        """Load trained models and feature engineering components"""
        try:
            self.fraud_models.load_models(self.model_path_prefix)
            self.logger.info("Models loaded successfully")
            
            # Load feature engineering components if they exist
            # In practice, you'd save and load the feature engineer state
            # For now, we'll initialize it fresh
            
        except Exception as e:
            self.logger.error(f"Error loading models: {str(e)}")
            raise
    
    def add_transaction(self, transaction_data):
        """Add a new transaction to the monitoring queue"""
        try:
            # Validate transaction data
            required_fields = ['transaction_id', 'user_id', 'amount', 'merchant_category', 
                             'location', 'timestamp']
            
            for field in required_fields:
                if field not in transaction_data:
                    raise ValueError(f"Missing required field: {field}")
            
            # Add timestamp if not provided
            if 'timestamp' not in transaction_data:
                transaction_data['timestamp'] = datetime.now()
            
            # Add to queue for processing
            self.transaction_queue.put(transaction_data)
            
        except Exception as e:
            self.logger.error(f"Error adding transaction: {str(e)}")
    
    def process_transaction(self, transaction_data):
        """Process a single transaction and check for fraud"""
        start_time = time.time()
        
        try:
            # Convert to DataFrame
            transaction_df = pd.DataFrame([transaction_data])
            
            # Add to transaction history
            self.update_transaction_history(transaction_df)
            
            # Engineer features
            # For real-time processing, we need the full history for user-based features
            full_data = pd.concat([self.transaction_history, transaction_df], ignore_index=True)
            
            # Engineer features for the latest transaction
            engineered_data = self.feature_engineer.engineer_features(
                full_data.tail(1), fit=False, select_features=True
            )
            
            # Prepare features for prediction
            feature_cols = [col for col in engineered_data.columns if col not in [
                'transaction_id', 'user_id', 'timestamp', 'is_fraud'
            ]]
            
            X = engineered_data[feature_cols].fillna(0)
            
            # Make prediction
            fraud_probability, fraud_prediction = self.fraud_models.predict_fraud(X, use_ensemble=True)
            
            # Create result
            result = {
                'transaction_id': transaction_data['transaction_id'],
                'user_id': transaction_data['user_id'],
                'amount': transaction_data['amount'],
                'timestamp': transaction_data['timestamp'],
                'fraud_probability': float(fraud_probability[0]),
                'is_fraud_predicted': bool(fraud_prediction[0]),
                'risk_level': self.get_risk_level(fraud_probability[0]),
                'processing_time': time.time() - start_time
            }
            
            # Update statistics
            self.update_statistics(result)
            
            # Check if alert should be sent
            if self.should_alert(result):
                self.send_alert(result)
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error processing transaction {transaction_data.get('transaction_id', 'unknown')}: {str(e)}")
            return None
    
    def update_transaction_history(self, new_transaction):
        """Update the transaction history with new transaction"""
        self.transaction_history = pd.concat([self.transaction_history, new_transaction], ignore_index=True)
        
        # Keep only recent transactions to manage memory
        if len(self.transaction_history) > self.max_history_size:
            self.transaction_history = self.transaction_history.tail(self.max_history_size)
    
    def get_risk_level(self, fraud_probability):
        """Categorize transaction risk level"""
        if fraud_probability >= self.fraud_threshold:
            return 'HIGH'
        elif fraud_probability >= self.high_risk_threshold:
            return 'MEDIUM'
        else:
            return 'LOW'
    
    def should_alert(self, result):
        """Determine if an alert should be sent"""
        return (result['fraud_probability'] >= self.fraud_threshold or
                result['is_fraud_predicted'])
    
    def send_alert(self, result):
        """Send fraud alert"""
        alert = {
            'alert_id': f"ALERT_{int(time.time())}_{result['transaction_id']}",
            'transaction_id': result['transaction_id'],
            'user_id': result['user_id'],
            'amount': result['amount'],
            'fraud_probability': result['fraud_probability'],
            'risk_level': result['risk_level'],
            'timestamp': result['timestamp'],
            'alert_time': datetime.now(),
            'message': f"FRAUD ALERT: Transaction {result['transaction_id']} flagged with {result['fraud_probability']:.2%} fraud probability"
        }
        
        # Add to alert queue
        self.alert_queue.put(alert)
        
        # Log alert
        self.logger.warning(f"FRAUD ALERT: {alert['message']}")
        
        # Update alert statistics
        self.stats['last_alert_time'] = alert['alert_time']
    
    def update_statistics(self, result):
        """Update monitoring statistics"""
        self.stats['total_transactions'] += 1
        
        if result['is_fraud_predicted']:
            self.stats['flagged_transactions'] += 1
        
        if result['risk_level'] in ['MEDIUM', 'HIGH']:
            self.stats['high_risk_transactions'] += 1
        
        # Update average processing time
        current_avg = self.stats['avg_processing_time']
        n = self.stats['total_transactions']
        self.stats['avg_processing_time'] = ((current_avg * (n-1)) + result['processing_time']) / n
    
    def monitoring_loop(self):
        """Main monitoring loop that processes transactions"""
        self.logger.info("Starting transaction monitoring loop...")
        
        while self.is_monitoring:
            try:
                # Get transaction from queue (with timeout)
                transaction_data = self.transaction_queue.get(timeout=1.0)
                
                # Process transaction
                result = self.process_transaction(transaction_data)
                
                if result:
                    self.logger.info(f"Processed transaction {result['transaction_id']} - Risk: {result['risk_level']} ({result['fraud_probability']:.2%})")
                
                # Mark task as done
                self.transaction_queue.task_done()
                
            except queue.Empty:
                # No transactions to process, continue
                continue
            except Exception as e:
                self.logger.error(f"Error in monitoring loop: {str(e)}")
    
    def start_monitoring(self):
        """Start the real-time monitoring"""
        if not self.is_monitoring:
            self.is_monitoring = True
            self.monitoring_thread = threading.Thread(target=self.monitoring_loop)
            self.monitoring_thread.daemon = True
            self.monitoring_thread.start()
            self.logger.info("Transaction monitoring started")
        else:
            self.logger.warning("Monitoring is already running")
    
    def stop_monitoring(self):
        """Stop the real-time monitoring"""
        if self.is_monitoring:
            self.is_monitoring = False
            if self.monitoring_thread:
                self.monitoring_thread.join()
            self.logger.info("Transaction monitoring stopped")
        else:
            self.logger.warning("Monitoring is not running")
    
    def get_alerts(self, limit=None):
        """Get recent alerts"""
        alerts = []
        count = 0
        
        while not self.alert_queue.empty() and (limit is None or count < limit):
            alerts.append(self.alert_queue.get())
            count += 1
        
        return alerts
    
    def get_statistics(self):
        """Get current monitoring statistics"""
        stats = self.stats.copy()
        stats['fraud_rate'] = (stats['flagged_transactions'] / stats['total_transactions'] 
                              if stats['total_transactions'] > 0 else 0)
        stats['high_risk_rate'] = (stats['high_risk_transactions'] / stats['total_transactions'] 
                                  if stats['total_transactions'] > 0 else 0)
        return stats
    
    def simulate_transaction_stream(self, num_transactions=100, delay=1.0):
        """Simulate a stream of transactions for testing"""
        from src.data_generator import TransactionGenerator
        
        generator = TransactionGenerator()
        
        # Generate some user profiles
        user_profiles = {}
        for i in range(10):
            user_id = f"USER_{i:06d}"
            user_profiles[user_id] = generator.generate_user_profile(user_id)
        
        self.logger.info(f"Starting simulation of {num_transactions} transactions...")
        
        for i in range(num_transactions):
            # Generate random transaction
            user_id = np.random.choice(list(user_profiles.keys()))
            user_profile = user_profiles[user_id]
            
            # 95% normal, 5% fraudulent
            if np.random.random() < 0.05:
                pattern_type = np.random.choice(['unusual_amount', 'rapid_succession', 'geographic_anomaly'])
                transaction = generator.generate_fraudulent_transaction(
                    user_profile, datetime.now(), pattern_type
                )
            else:
                transaction = generator.generate_normal_transaction(
                    user_profile, datetime.now()
                )
            
            # Add transaction to monitoring queue
            self.add_transaction(transaction)
            
            # Wait before next transaction
            time.sleep(delay)
        
        self.logger.info("Transaction simulation completed")

class AlertManager:
    def __init__(self):
        """Initialize alert management system"""
        self.alerts = []
        self.alert_subscribers = []
        
    def subscribe_to_alerts(self, callback_function):
        """Subscribe to fraud alerts"""
        self.alert_subscribers.append(callback_function)
    
    def process_alert(self, alert):
        """Process and distribute alerts to subscribers"""
        self.alerts.append(alert)
        
        # Notify all subscribers
        for callback in self.alert_subscribers:
            try:
                callback(alert)
            except Exception as e:
                print(f"Error in alert callback: {str(e)}")
    
    def get_recent_alerts(self, hours=24):
        """Get alerts from the last N hours"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        return [alert for alert in self.alerts 
                if alert['alert_time'] >= cutoff_time]
    
    def export_alerts(self, filename='fraud_alerts.json'):
        """Export alerts to JSON file"""
        with open(filename, 'w') as f:
            json.dump(self.alerts, f, indent=2, default=str)

def email_alert_callback(alert):
    """Example callback function for email alerts"""
    print(f"EMAIL ALERT: {alert['message']}")
    # In practice, you would send an actual email here

def sms_alert_callback(alert):
    """Example callback function for SMS alerts"""
    print(f"SMS ALERT: Transaction {alert['transaction_id']} flagged as fraud")
    # In practice, you would send an actual SMS here

if __name__ == "__main__":
    # Test the monitoring system
    print("Testing real-time fraud monitoring system...")
    
    # Initialize monitor
    monitor = TransactionMonitor()
    
    # Initialize alert manager
    alert_manager = AlertManager()
    alert_manager.subscribe_to_alerts(email_alert_callback)
    alert_manager.subscribe_to_alerts(sms_alert_callback)
    
    # Start monitoring
    monitor.start_monitoring()
    
    try:
        # Simulate transaction stream
        monitor.simulate_transaction_stream(num_transactions=50, delay=0.5)
        
        # Wait for processing to complete
        time.sleep(5)
        
        # Get statistics
        stats = monitor.get_statistics()
        print(f"\\nMonitoring Statistics:")
        print(f"Total transactions: {stats['total_transactions']}")
        print(f"Flagged transactions: {stats['flagged_transactions']}")
        print(f"Fraud rate: {stats['fraud_rate']:.2%}")
        print(f"Average processing time: {stats['avg_processing_time']:.4f} seconds")
        
        # Get alerts
        alerts = monitor.get_alerts()
        print(f"\\nAlerts generated: {len(alerts)}")
        for alert in alerts:
            print(f"  - {alert['message']}")
        
    finally:
        # Stop monitoring
        monitor.stop_monitoring()
        print("\\nMonitoring system test completed")
