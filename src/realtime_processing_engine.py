"""
Real-Time Processing Engine
==========================

This module implements a high-performance real-time transaction processing
system capable of sub-25ms fraud detection with:
- Parallel processing architecture
- Memory-efficient feature computation
- Predictive alert system
- Adaptive performance monitoring
- Load balancing and scaling
"""

import time
import threading
import queue
import json
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any, Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
import psutil
import logging
from dataclasses import dataclass
import warnings
warnings.filterwarnings('ignore')

@dataclass
class TransactionAlert:
    """Transaction alert data structure."""
    transaction_id: str
    risk_score: float
    risk_level: str
    alert_type: str
    timestamp: datetime
    processing_time_ms: float
    features: Dict[str, Any]
    model_predictions: Dict[str, float]
    intervention_required: bool

@dataclass
class ProcessingMetrics:
    """Processing performance metrics."""
    transactions_processed: int
    average_processing_time_ms: float
    max_processing_time_ms: float
    min_processing_time_ms: float
    fraud_detected_count: int
    alerts_generated: int
    system_load_cpu: float
    system_load_memory: float

class RealTimeProcessor:
    """
    High-performance real-time transaction processing engine with
    sub-25ms fraud detection capabilities.
    """
    
    def __init__(self, ensemble_model, feature_engineer, max_workers: int = 4):
        """Initialize the real-time processor."""
        self.ensemble_model = ensemble_model
        self.feature_engineer = feature_engineer
        self.max_workers = max_workers
        
        # Processing queues
        self.transaction_queue = queue.Queue(maxsize=10000)
        self.alert_queue = queue.Queue(maxsize=1000)
        
        # Performance monitoring
        self.processing_metrics = ProcessingMetrics(
            transactions_processed=0,
            average_processing_time_ms=0.0,
            max_processing_time_ms=0.0,
            min_processing_time_ms=float('inf'),
            fraud_detected_count=0,
            alerts_generated=0,
            system_load_cpu=0.0,
            system_load_memory=0.0
        )
        
        # Thread management
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.processing_active = False
        self.monitor_thread = None
        
        # Alert thresholds
        self.alert_thresholds = {
            'LOW': 0.3,
            'MEDIUM': 0.5,
            'HIGH': 0.7,
            'CRITICAL': 0.9
        }
        
        # Performance optimization
        self.feature_cache = {}
        self.model_cache = {}
        self.processing_times = []
        
        # Logging setup
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        print("⚡ Real-time processor initialized")
        print(f"🔧 Max workers: {max_workers}")
        print(f"📊 Alert thresholds: {self.alert_thresholds}")
    
    def start_processing(self):
        """Start the real-time processing system."""
        
        print("🚀 Starting real-time processing system...")
        self.processing_active = True
        
        # Start processing threads
        for _ in range(self.max_workers):
            self.executor.submit(self._process_transactions_worker)
        
        # Start monitoring thread
        self.monitor_thread = threading.Thread(target=self._monitor_performance)
        self.monitor_thread.daemon = True
        self.monitor_thread.start()
        
        print("✅ Real-time processing system started")
    
    def stop_processing(self):
        """Stop the real-time processing system."""
        
        print("🛑 Stopping real-time processing system...")
        self.processing_active = False
        
        # Shutdown executor
        self.executor.shutdown(wait=True)
        
        print("✅ Real-time processing system stopped")
    
    def process_transaction(self, transaction_data: Dict) -> TransactionAlert:
        """
        Process a single transaction with high-performance optimization.
        Target: <25ms processing time.
        """
        
        start_time = time.time()
        
        try:
            # Step 1: Fast feature extraction (target: <10ms)
            features = self._extract_features_optimized(transaction_data)
            
            # Step 2: Model prediction (target: <10ms)
            predictions = self._get_model_predictions_optimized(features)
            
            # Step 3: Risk assessment (target: <3ms)
            risk_assessment = self._assess_risk_fast(predictions, features)
            
            # Step 4: Alert generation (target: <2ms)
            alert = self._generate_alert(transaction_data, risk_assessment, predictions, features)
            
            # Calculate processing time
            processing_time = (time.time() - start_time) * 1000  # Convert to ms
            alert.processing_time_ms = processing_time
            
            # Update metrics
            self._update_processing_metrics(processing_time, alert)
            
            return alert
            
        except Exception as e:
            self.logger.error(f"Error processing transaction {transaction_data.get('transaction_id', 'unknown')}: {e}")
            
            # Return safe alert for errors
            return TransactionAlert(
                transaction_id=transaction_data.get('transaction_id', 'unknown'),
                risk_score=0.5,
                risk_level='MEDIUM',
                alert_type='PROCESSING_ERROR',
                timestamp=datetime.now(),
                processing_time_ms=(time.time() - start_time) * 1000,
                features={},
                model_predictions={},
                intervention_required=True
            )
    
    def _extract_features_optimized(self, transaction_data: Dict) -> Dict[str, float]:
        """Optimized feature extraction for real-time processing."""
        
        # Check cache first
        cache_key = self._generate_cache_key(transaction_data)
        if cache_key in self.feature_cache:
            return self.feature_cache[cache_key]
        
        # Fast feature computation
        features = {}
        
        # Basic numerical features (no computation required)
        basic_features = ['amount', 'hour', 'day_of_week', 'decision_latency_seconds', 
                         'confidence_level', 'stress_level_indicator', 'typing_speed_wpm']
        for feature in basic_features:
            features[feature] = transaction_data.get(feature, 0)
        
        # Fast computed features
        features['amount_log'] = np.log1p(features['amount'])
        features['is_weekend'] = int(features['day_of_week'] >= 5)
        features['is_night'] = int(features['hour'] < 6 or features['hour'] > 22)
        features['is_unusual_hour'] = int(features['hour'] < 6 or features['hour'] > 23)
        
        # Cognitive risk indicators
        features['cognitive_risk_fast'] = (
            (1 - features['confidence_level']) * 0.4 +
            features['stress_level_indicator'] * 0.3 +
            min(features['decision_latency_seconds'] / 30.0, 1.0) * 0.3
        )
        
        # Behavioral indicators
        features['behavioral_risk_fast'] = (
            transaction_data.get('typing_rhythm_consistency', 1) * 0.5 +
            transaction_data.get('click_precision', 1) * 0.5
        )
        
        # Network risk (fast computation)
        features['network_risk_fast'] = (
            (1 - transaction_data.get('ip_reputation_score', 1)) * 0.4 +
            transaction_data.get('vpn_probability', 0) * 0.6
        )
        
        # Amount analysis
        features['amount_category'] = self._categorize_amount_fast(features['amount'])
        features['is_round_amount'] = int(features['amount'] % 10 == 0)
        
        # Cache result if cache not full
        if len(self.feature_cache) < 1000:
            self.feature_cache[cache_key] = features
        
        return features
    
    def _get_model_predictions_optimized(self, features: Dict[str, float]) -> Dict[str, float]:
        """Optimized model prediction for real-time processing."""
        
        # Convert features to format expected by models
        feature_vector = self._features_dict_to_vector(features)
        
        # Use cached predictions if available
        feature_hash = hash(str(sorted(features.items())))
        if feature_hash in self.model_cache:
            return self.model_cache[feature_hash]
        
        # Get ensemble prediction
        try:
            fraud_probability = self.ensemble_model.predict_fraud_probability(
                pd.DataFrame([feature_vector])
            )[0]
        except:
            fraud_probability = 0.5  # Safe default
        
        predictions = {
            'ensemble_fraud_probability': fraud_probability,
            'risk_score': fraud_probability
        }
        
        # Cache if not full
        if len(self.model_cache) < 500:
            self.model_cache[feature_hash] = predictions
        
        return predictions
    
    def _assess_risk_fast(self, predictions: Dict[str, float], 
                         features: Dict[str, float]) -> Dict[str, Any]:
        """Fast risk assessment and classification."""
        
        base_risk = predictions['risk_score']
        
        # Apply risk modifiers
        risk_modifiers = 0
        
        # High-risk indicators
        if features.get('is_night', 0) == 1:
            risk_modifiers += 0.1
        
        if features.get('amount_category', 0) >= 4:  # Large amounts
            risk_modifiers += 0.15
        
        if features.get('cognitive_risk_fast', 0) > 0.7:
            risk_modifiers += 0.2
        
        if features.get('network_risk_fast', 0) > 0.7:
            risk_modifiers += 0.25
        
        # Final risk score
        final_risk = min(base_risk + risk_modifiers, 1.0)
        
        # Risk level classification
        if final_risk >= self.alert_thresholds['CRITICAL']:
            risk_level = 'CRITICAL'
            intervention_required = True
        elif final_risk >= self.alert_thresholds['HIGH']:
            risk_level = 'HIGH'
            intervention_required = True
        elif final_risk >= self.alert_thresholds['MEDIUM']:
            risk_level = 'MEDIUM'
            intervention_required = False
        else:
            risk_level = 'LOW'
            intervention_required = False
        
        return {
            'risk_score': final_risk,
            'risk_level': risk_level,
            'intervention_required': intervention_required,
            'risk_modifiers': risk_modifiers
        }
    
    def _generate_alert(self, transaction_data: Dict, risk_assessment: Dict, 
                       predictions: Dict, features: Dict) -> TransactionAlert:
        """Generate transaction alert."""
        
        alert_type = 'FRAUD_DETECTION'
        if risk_assessment['risk_level'] == 'CRITICAL':
            alert_type = 'IMMEDIATE_BLOCK'
        elif risk_assessment['risk_level'] == 'HIGH':
            alert_type = 'MANUAL_REVIEW'
        elif risk_assessment['risk_level'] == 'MEDIUM':
            alert_type = 'ENHANCED_MONITORING'
        else:
            alert_type = 'NORMAL_PROCESSING'
        
        return TransactionAlert(
            transaction_id=transaction_data.get('transaction_id', 'unknown'),
            risk_score=risk_assessment['risk_score'],
            risk_level=risk_assessment['risk_level'],
            alert_type=alert_type,
            timestamp=datetime.now(),
            processing_time_ms=0.0,  # Will be set by caller
            features=features,
            model_predictions=predictions,
            intervention_required=risk_assessment['intervention_required']
        )
    
    def _process_transactions_worker(self):
        """Worker thread for processing transactions."""
        
        while self.processing_active:
            try:
                # Get transaction from queue (timeout to check if still active)
                transaction_data = self.transaction_queue.get(timeout=1)
                
                # Process transaction
                alert = self.process_transaction(transaction_data)
                
                # Add alert to queue
                if not self.alert_queue.full():
                    self.alert_queue.put(alert)
                
                # Mark task as done
                self.transaction_queue.task_done()
                
            except queue.Empty:
                continue
            except Exception as e:
                self.logger.error(f"Worker error: {e}")
    
    def _monitor_performance(self):
        """Monitor system performance and update metrics."""
        
        while self.processing_active:
            try:
                # Update system metrics
                self.processing_metrics.system_load_cpu = psutil.cpu_percent()
                self.processing_metrics.system_load_memory = psutil.virtual_memory().percent
                
                # Clean up caches if they get too large
                if len(self.feature_cache) > 1000:
                    # Remove oldest entries
                    cache_items = list(self.feature_cache.items())
                    self.feature_cache = dict(cache_items[-500:])
                
                if len(self.model_cache) > 500:
                    cache_items = list(self.model_cache.items())
                    self.model_cache = dict(cache_items[-250:])
                
                # Sleep for monitoring interval
                time.sleep(5)
                
            except Exception as e:
                self.logger.error(f"Monitoring error: {e}")
    
    def _update_processing_metrics(self, processing_time_ms: float, alert: TransactionAlert):
        """Update processing performance metrics."""
        
        self.processing_metrics.transactions_processed += 1
        
        # Update processing time metrics
        self.processing_times.append(processing_time_ms)
        if len(self.processing_times) > 1000:  # Keep only recent times
            self.processing_times = self.processing_times[-1000:]
        
        self.processing_metrics.average_processing_time_ms = np.mean(self.processing_times)
        self.processing_metrics.max_processing_time_ms = max(
            self.processing_metrics.max_processing_time_ms, processing_time_ms
        )
        self.processing_metrics.min_processing_time_ms = min(
            self.processing_metrics.min_processing_time_ms, processing_time_ms
        )
        
        # Update fraud detection metrics
        if alert.risk_level in ['HIGH', 'CRITICAL']:
            self.processing_metrics.fraud_detected_count += 1
        
        if alert.intervention_required:
            self.processing_metrics.alerts_generated += 1
    
    def _generate_cache_key(self, transaction_data: Dict) -> str:
        """Generate cache key for features."""
        key_fields = ['amount', 'merchant_category', 'hour', 'day_of_week', 
                     'confidence_level', 'stress_level_indicator']
        key_values = [str(transaction_data.get(field, '')) for field in key_fields]
        return '|'.join(key_values)
    
    def _categorize_amount_fast(self, amount: float) -> int:
        """Fast amount categorization."""
        if amount <= 10:
            return 1
        elif amount <= 50:
            return 2
        elif amount <= 200:
            return 3
        elif amount <= 1000:
            return 4
        else:
            return 5
    
    def _features_dict_to_vector(self, features: Dict[str, float]) -> Dict[str, float]:
        """Convert features dictionary to vector format expected by models."""
        
        # Expected feature names for the model
        expected_features = [
            'amount', 'amount_log', 'hour', 'day_of_week', 'is_weekend', 'is_night',
            'decision_latency_seconds', 'confidence_level', 'stress_level_indicator',
            'typing_speed_wpm', 'cognitive_risk_fast', 'behavioral_risk_fast',
            'network_risk_fast', 'is_round_amount', 'amount_category'
        ]
        
        vector = {}
        for feature in expected_features:
            vector[feature] = features.get(feature, 0)
        
        return vector
    
    def add_transaction(self, transaction_data: Dict) -> bool:
        """Add transaction to processing queue."""
        
        try:
            self.transaction_queue.put(transaction_data, timeout=0.1)
            return True
        except queue.Full:
            self.logger.warning("Transaction queue full, dropping transaction")
            return False
    
    def get_alerts(self, max_alerts: int = 10) -> List[TransactionAlert]:
        """Get pending alerts from the alert queue."""
        
        alerts = []
        for _ in range(max_alerts):
            try:
                alert = self.alert_queue.get_nowait()
                alerts.append(alert)
            except queue.Empty:
                break
        
        return alerts
    
    def get_performance_metrics(self) -> ProcessingMetrics:
        """Get current performance metrics."""
        return self.processing_metrics
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get comprehensive performance summary."""
        
        metrics = self.processing_metrics
        
        # Calculate additional metrics
        fraud_rate = (metrics.fraud_detected_count / max(metrics.transactions_processed, 1)) * 100
        alert_rate = (metrics.alerts_generated / max(metrics.transactions_processed, 1)) * 100
        
        # Processing speed analysis
        if self.processing_times:
            percentile_95 = np.percentile(self.processing_times, 95)
            percentile_99 = np.percentile(self.processing_times, 99)
        else:
            percentile_95 = 0
            percentile_99 = 0
        
        return {
            'total_transactions_processed': metrics.transactions_processed,
            'average_processing_time_ms': round(metrics.average_processing_time_ms, 2),
            'max_processing_time_ms': round(metrics.max_processing_time_ms, 2),
            'min_processing_time_ms': round(metrics.min_processing_time_ms, 2),
            'p95_processing_time_ms': round(percentile_95, 2),
            'p99_processing_time_ms': round(percentile_99, 2),
            'fraud_detection_rate_percent': round(fraud_rate, 2),
            'alert_generation_rate_percent': round(alert_rate, 2),
            'system_cpu_usage_percent': round(metrics.system_load_cpu, 1),
            'system_memory_usage_percent': round(metrics.system_load_memory, 1),
            'cache_efficiency': {
                'feature_cache_size': len(self.feature_cache),
                'model_cache_size': len(self.model_cache)
            },
            'performance_target_achievement': {
                'sub_25ms_target': metrics.average_processing_time_ms < 25,
                'sub_20ms_achievement': metrics.average_processing_time_ms < 20,
                'sub_15ms_achievement': metrics.average_processing_time_ms < 15
            }
        }

# Example usage and testing
if __name__ == "__main__":
    print("⚡ Testing Real-Time Processing Engine...")
    
    # Mock ensemble model for testing
    class MockEnsembleModel:
        def predict_fraud_probability(self, X):
            return np.random.random(len(X))
    
    # Mock feature engineer for testing
    class MockFeatureEngineer:
        pass
    
    # Initialize processor
    mock_model = MockEnsembleModel()
    mock_feature_engineer = MockFeatureEngineer()
    
    processor = RealTimeProcessor(mock_model, mock_feature_engineer, max_workers=2)
    
    # Test single transaction processing
    sample_transaction = {
        'transaction_id': 'test_001',
        'amount': 150.50,
        'hour': 14,
        'day_of_week': 2,
        'decision_latency_seconds': 3.5,
        'confidence_level': 0.85,
        'stress_level_indicator': 0.2,
        'typing_speed_wpm': 220,
        'typing_rhythm_consistency': 0.9,
        'click_precision': 0.85,
        'ip_reputation_score': 0.9,
        'vpn_probability': 0.1,
        'merchant_category': 'grocery'
    }
    
    # Process transaction
    start_time = time.time()
    alert = processor.process_transaction(sample_transaction)
    processing_time = (time.time() - start_time) * 1000
    
    print(f"✅ Transaction processed in {processing_time:.2f}ms")
    print(f"🎯 Alert generated: {alert.risk_level} risk, {alert.alert_type}")
    print(f"📊 Risk score: {alert.risk_score:.3f}")
    
    # Performance summary
    summary = processor.get_performance_summary()
    print(f"\n📈 Performance Summary:")
    print(f"   Average processing time: {summary['average_processing_time_ms']:.2f}ms")
    print(f"   Sub-25ms target achieved: {summary['performance_target_achievement']['sub_25ms_target']}")
    
    print("✅ Real-time processing engine ready!")
