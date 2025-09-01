"""
Advanced Fraud Detection System Test Suite
==========================================

Comprehensive testing script to validate all components of the
advanced fraud detection system and generate performance reports.
"""

import sys
import os
import time
import traceback
import pandas as pd
import numpy as np
from datetime import datetime
import json

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Import all system components
from src.advanced_data_generator import AdvancedDataGenerator
from src.advanced_feature_engineering import AdvancedFeatureEngineer
from src.advanced_ensemble_models import AdvancedEnsembleSystem
from src.realtime_processing_engine import RealTimeProcessor

class SystemTester:
    """Comprehensive test suite for the advanced fraud detection system."""
    
    def __init__(self):
        """Initialize the system tester."""
        self.results = {
            'test_summary': {},
            'performance_metrics': {},
            'errors': [],
            'warnings': []
        }
        self.start_time = datetime.now()
        
    def log_result(self, test_name, status, details=None, time_taken=None):
        """Log test results."""
        self.results['test_summary'][test_name] = {
            'status': status,
            'details': details or {},
            'time_taken_seconds': time_taken,
            'timestamp': datetime.now().isoformat()
        }
        
        status_icon = "✅" if status == "PASS" else "❌" if status == "FAIL" else "⚠️"
        time_str = f" ({time_taken:.2f}s)" if time_taken else ""
        print(f"{status_icon} {test_name}{time_str}")
        
        if details:
            for key, value in details.items():
                print(f"   {key}: {value}")
    
    def test_data_generation(self):
        """Test the advanced data generation system."""
        print("\n🔄 Testing Data Generation System...")
        
        try:
            start_time = time.time()
            
            # Initialize generator
            generator = AdvancedDataGenerator(seed=42)
            
            # Test basic generation
            data = generator.generate_advanced_transactions(
                num_transactions=1000, fraud_rate=0.05
            )
            
            # Validate data structure
            expected_columns = [
                'transaction_id', 'user_id', 'amount', 'merchant_name',
                'merchant_category', 'timestamp', 'is_fraud',
                'cognitive_risk_score', 'network_risk_score', 'synthetic_risk_score'
            ]
            
            missing_columns = [col for col in expected_columns if col not in data.columns]
            
            # Check fraud rate
            actual_fraud_rate = data['is_fraud'].mean()
            fraud_rate_error = abs(actual_fraud_rate - 0.05)
            
            # Check data quality
            null_percentage = (data.isnull().sum().sum() / (len(data) * len(data.columns))) * 100
            
            end_time = time.time()
            time_taken = end_time - start_time
            
            if missing_columns:
                self.log_result(
                    "Data Generation",
                    "FAIL",
                    {
                        'missing_columns': missing_columns,
                        'fraud_rate_error': f"{fraud_rate_error:.4f}",
                        'null_percentage': f"{null_percentage:.2f}%"
                    },
                    time_taken
                )
                return False
            
            status = "PASS" if fraud_rate_error < 0.02 and null_percentage < 1 else "WARNING"
            
            self.log_result(
                "Data Generation",
                status,
                {
                    'transactions_generated': len(data),
                    'fraud_rate': f"{actual_fraud_rate:.4f}",
                    'fraud_rate_error': f"{fraud_rate_error:.4f}",
                    'null_percentage': f"{null_percentage:.2f}%",
                    'unique_users': data['user_id'].nunique(),
                    'cognitive_features': 'cognitive_risk_score' in data.columns,
                    'behavioral_features': 'decision_latency_seconds' in data.columns
                },
                time_taken
            )
            
            return data
            
        except Exception as e:
            self.log_result(
                "Data Generation",
                "FAIL",
                {'error': str(e), 'traceback': traceback.format_exc()},
                time.time() - start_time
            )
            return None
    
    def test_feature_engineering(self, data):
        """Test the advanced feature engineering system."""
        print("\n🔄 Testing Feature Engineering System...")
        
        if data is None:
            self.log_result("Feature Engineering", "SKIP", {'reason': 'No input data'})
            return None
        
        try:
            start_time = time.time()
            
            # Initialize feature engineer
            feature_engineer = AdvancedFeatureEngineer()
            
            # Create features
            feature_data = feature_engineer.create_advanced_features(data)
            
            # Count features
            original_cols = set(data.columns)
            new_cols = set(feature_data.columns) - original_cols
            feature_count = len(new_cols)
            
            # Validate feature categories
            cognitive_features = [col for col in new_cols if 'cognitive' in col.lower()]
            temporal_features = [col for col in new_cols if 'temporal' in col.lower() or 'time' in col.lower()]
            network_features = [col for col in new_cols if 'network' in col.lower() or 'user_' in col.lower()]
            
            # Check for NaN values in features
            nan_features = feature_data[list(new_cols)].isnull().any()
            problematic_features = nan_features[nan_features].index.tolist()
            
            end_time = time.time()
            time_taken = end_time - start_time
            
            status = "PASS" if feature_count >= 50 and len(problematic_features) < 5 else "WARNING"
            
            self.log_result(
                "Feature Engineering",
                status,
                {
                    'total_features_created': feature_count,
                    'cognitive_features': len(cognitive_features),
                    'temporal_features': len(temporal_features),
                    'network_features': len(network_features),
                    'problematic_features': len(problematic_features),
                    'feature_density': f"{(1 - feature_data.isnull().mean().mean()):.3f}"
                },
                time_taken
            )
            
            return feature_data
            
        except Exception as e:
            self.log_result(
                "Feature Engineering",
                "FAIL",
                {'error': str(e), 'traceback': traceback.format_exc()},
                time.time() - start_time
            )
            return None
    
    def test_model_training(self, feature_data):
        """Test the advanced ensemble model system."""
        print("\n🔄 Testing Model Training System...")
        
        if feature_data is None:
            self.log_result("Model Training", "SKIP", {'reason': 'No feature data'})
            return None
        
        try:
            start_time = time.time()
            
            # Prepare training data
            feature_columns = [col for col in feature_data.columns if col not in [
                'transaction_id', 'user_id', 'timestamp', 'merchant_name', 'merchant_id',
                'device_id', 'user_agent', 'pre_transaction_events', 'is_fraud', 'is_synthetic_user',
                'datetime'
            ]]
            
            X = feature_data[feature_columns]
            y = feature_data['is_fraud']
            
            # Initialize ensemble
            ensemble = AdvancedEnsembleSystem(random_state=42)
            
            # Train models
            results = ensemble.train_ensemble(X, y)
            
            # Validate results
            ensemble_auc = results.get('ensemble_auc', 0)
            ensemble_accuracy = results.get('ensemble_accuracy', 0)
            individual_performance = results.get('individual_performance', {})
            
            # Check model diversity
            model_count = len(individual_performance)
            min_auc = min([perf['auc'] for perf in individual_performance.values()]) if individual_performance else 0
            max_auc = max([perf['auc'] for perf in individual_performance.values()]) if individual_performance else 0
            
            end_time = time.time()
            time_taken = end_time - start_time
            
            status = "PASS" if ensemble_auc >= 0.85 and model_count >= 3 else "WARNING"
            
            self.log_result(
                "Model Training",
                status,
                {
                    'ensemble_auc': f"{ensemble_auc:.4f}",
                    'ensemble_accuracy': f"{ensemble_accuracy:.4f}",
                    'models_trained': model_count,
                    'min_individual_auc': f"{min_auc:.4f}",
                    'max_individual_auc': f"{max_auc:.4f}",
                    'feature_count': len(feature_columns),
                    'training_samples': len(X)
                },
                time_taken
            )
            
            return ensemble, results
            
        except Exception as e:
            self.log_result(
                "Model Training",
                "FAIL",
                {'error': str(e), 'traceback': traceback.format_exc()},
                time.time() - start_time
            )
            return None, None
    
    def test_realtime_processing(self, ensemble, feature_data):
        """Test the real-time processing engine."""
        print("\n🔄 Testing Real-time Processing System...")
        
        if ensemble is None or feature_data is None:
            self.log_result("Real-time Processing", "SKIP", 
                          {'reason': 'No trained model or feature data'})
            return None
        
        try:
            start_time = time.time()
            
            # Initialize processor
            processor = RealTimeProcessor(ensemble)
            
            # Test with sample transactions
            test_transactions = feature_data.head(100).to_dict('records')
            
            processing_times = []
            predictions = []
            
            for transaction in test_transactions:
                start_pred = time.time()
                result = processor.process_transaction(transaction)
                end_pred = time.time()
                
                processing_time_ms = (end_pred - start_pred) * 1000
                processing_times.append(processing_time_ms)
                predictions.append(result)
            
            # Calculate performance metrics
            avg_processing_time = np.mean(processing_times)
            max_processing_time = np.max(processing_times)
            sub_25ms_percentage = (np.array(processing_times) < 25).mean() * 100
            
            # Check prediction quality
            valid_predictions = sum(1 for pred in predictions if pred is not None)
            prediction_success_rate = valid_predictions / len(test_transactions) * 100
            
            end_time = time.time()
            time_taken = end_time - start_time
            
            status = "PASS" if avg_processing_time < 50 and prediction_success_rate > 95 else "WARNING"
            
            self.log_result(
                "Real-time Processing",
                status,
                {
                    'avg_processing_time_ms': f"{avg_processing_time:.2f}",
                    'max_processing_time_ms': f"{max_processing_time:.2f}",
                    'sub_25ms_percentage': f"{sub_25ms_percentage:.1f}%",
                    'prediction_success_rate': f"{prediction_success_rate:.1f}%",
                    'transactions_processed': len(test_transactions),
                    'throughput_per_second': f"{len(test_transactions)/time_taken:.1f}"
                },
                time_taken
            )
            
            return processor
            
        except Exception as e:
            self.log_result(
                "Real-time Processing",
                "FAIL",
                {'error': str(e), 'traceback': traceback.format_exc()},
                time.time() - start_time
            )
            return None
    
    def test_end_to_end_pipeline(self):
        """Test the complete end-to-end pipeline."""
        print("\n🔄 Testing End-to-End Pipeline...")
        
        try:
            start_time = time.time()
            
            # Generate small dataset for E2E test
            generator = AdvancedDataGenerator(seed=42)
            data = generator.generate_advanced_transactions(
                num_transactions=500, fraud_rate=0.1
            )
            
            # Feature engineering
            feature_engineer = AdvancedFeatureEngineer()
            feature_data = feature_engineer.create_advanced_features(data)
            
            # Model training
            feature_columns = [col for col in feature_data.columns if col not in [
                'transaction_id', 'user_id', 'timestamp', 'merchant_name', 'merchant_id',
                'device_id', 'user_agent', 'pre_transaction_events', 'is_fraud', 'is_synthetic_user',
                'datetime'
            ]]
            
            X = feature_data[feature_columns]
            y = feature_data['is_fraud']
            
            ensemble = AdvancedEnsembleSystem(random_state=42)
            results = ensemble.train_ensemble(X, y)
            
            # Real-time processing test
            processor = RealTimeProcessor(ensemble)
            test_transaction = feature_data.iloc[0].to_dict()
            prediction = processor.process_transaction(test_transaction)
            
            end_time = time.time()
            time_taken = end_time - start_time
            
            status = "PASS" if prediction is not None and results['ensemble_auc'] > 0.7 else "FAIL"
            
            self.log_result(
                "End-to-End Pipeline",
                status,
                {
                    'pipeline_auc': f"{results['ensemble_auc']:.4f}",
                    'prediction_generated': prediction is not None,
                    'total_pipeline_time': f"{time_taken:.2f}s",
                    'data_generated': len(data),
                    'features_created': len(feature_columns),
                    'models_trained': len(results.get('individual_performance', {}))
                },
                time_taken
            )
            
            return True
            
        except Exception as e:
            self.log_result(
                "End-to-End Pipeline",
                "FAIL",
                {'error': str(e), 'traceback': traceback.format_exc()},
                time.time() - start_time
            )
            return False
    
    def run_comprehensive_test(self):
        """Run the complete test suite."""
        print("🚀 Starting Comprehensive System Test Suite")
        print("=" * 60)
        
        # Test individual components
        data = self.test_data_generation()
        feature_data = self.test_feature_engineering(data)
        ensemble, model_results = self.test_model_training(feature_data)
        processor = self.test_realtime_processing(ensemble, feature_data)
        
        # Test end-to-end pipeline
        self.test_end_to_end_pipeline()
        
        # Generate final report
        self.generate_test_report()
    
    def generate_test_report(self):
        """Generate a comprehensive test report."""
        print("\n📊 Test Suite Summary")
        print("=" * 60)
        
        total_tests = len(self.results['test_summary'])
        passed_tests = sum(1 for test in self.results['test_summary'].values() 
                          if test['status'] == 'PASS')
        warning_tests = sum(1 for test in self.results['test_summary'].values() 
                           if test['status'] == 'WARNING')
        failed_tests = sum(1 for test in self.results['test_summary'].values() 
                          if test['status'] == 'FAIL')
        
        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"⚠️ Warnings: {warning_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        # Calculate total time
        total_time = (datetime.now() - self.start_time).total_seconds()
        print(f"Total Time: {total_time:.2f} seconds")
        
        # System recommendations
        print("\n🎯 System Status")
        print("-" * 30)
        
        if failed_tests == 0:
            if warning_tests == 0:
                print("🟢 EXCELLENT: System is production-ready!")
            else:
                print("🟡 GOOD: System is functional with minor optimizations needed")
        else:
            print("🔴 ISSUES: System has critical problems that need attention")
        
        # Save detailed report
        report_data = {
            'test_results': self.results,
            'summary': {
                'total_tests': total_tests,
                'passed': passed_tests,
                'warnings': warning_tests,
                'failed': failed_tests,
                'success_rate': (passed_tests/total_tests)*100,
                'total_time_seconds': total_time
            },
            'timestamp': datetime.now().isoformat()
        }
        
        # Save to file
        os.makedirs('test_results', exist_ok=True)
        report_file = f"test_results/system_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(report_file, 'w') as f:
            json.dump(report_data, f, indent=2, default=str)
        
        print(f"\n📋 Detailed report saved to: {report_file}")
        
        return report_data

def main():
    """Main test execution."""
    print("🔬 Advanced Fraud Detection System - Test Suite")
    print("Starting comprehensive system validation...")
    print()
    
    tester = SystemTester()
    tester.run_comprehensive_test()
    
    print("\n🎉 Test suite completed!")
    print("Check the generated report for detailed results.")

if __name__ == "__main__":
    main()
