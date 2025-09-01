"""
Advanced Fraud Detection System - Main Application
================================================

This is the main orchestrator that brings together all components of the
advanced fraud detection system including data generation, feature engineering,
ensemble models, and real-time processing.
"""

import os
import sys
import time
import argparse
import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Import our advanced modules
from advanced_data_generator import AdvancedDataGenerator
from advanced_feature_engineering import AdvancedFeatureEngineer
from advanced_ensemble_models import AdvancedEnsembleSystem
from realtime_processing_engine import RealTimeProcessor

class AdvancedFraudDetectionSystem:
    """
    Main orchestrator for the advanced fraud detection system.
    Integrates all components for end-to-end fraud detection.
    """
    
    def __init__(self, config: dict = None):
        """Initialize the advanced fraud detection system."""
        
        print("🚀 Initializing Advanced Fraud Detection System...")
        
        # Default configuration
        self.config = {
            'data_generation': {
                'num_transactions': 10000,
                'fraud_rate': 0.05,
                'random_state': 42
            },
            'model_training': {
                'validation_split': 0.2,
                'random_state': 42
            },
            'real_time_processing': {
                'max_workers': 4,
                'target_processing_time_ms': 25
            }
        }
        
        if config:
            self.config.update(config)
        
        # Initialize components
        self.data_generator = None
        self.feature_engineer = None
        self.ensemble_model = None
        self.realtime_processor = None
        
        # Data storage
        self.training_data = None
        self.feature_data = None
        self.model_results = None
        
        print("✅ System initialized")
    
    def generate_advanced_data(self, num_transactions: int = None, 
                             fraud_rate: float = None, save_data: bool = True):
        """Generate advanced transaction data with cognitive behavioral patterns."""
        
        print("\n🧠 PHASE 1: ADVANCED DATA GENERATION")
        print("=" * 50)
        
        # Use config values if not specified
        num_transactions = num_transactions or self.config['data_generation']['num_transactions']
        fraud_rate = fraud_rate or self.config['data_generation']['fraud_rate']
        
        # Initialize data generator
        self.data_generator = AdvancedDataGenerator(
            seed=self.config['data_generation']['random_state']
        )
        
        # Generate data
        print(f"📊 Generating {num_transactions:,} transactions with {fraud_rate*100:.1f}% fraud rate...")
        self.training_data = self.data_generator.generate_advanced_transactions(
            num_transactions=num_transactions,
            fraud_rate=fraud_rate
        )
        
        # Save data if requested
        if save_data:
            data_dir = 'data'
            os.makedirs(data_dir, exist_ok=True)
            
            filename = f'advanced_transactions_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
            filepath = os.path.join(data_dir, filename)
            self.training_data.to_csv(filepath, index=False)
            print(f"💾 Data saved to {filepath}")
        
        # Display data summary
        print(f"\n📈 Data Generation Summary:")
        print(f"   Total transactions: {len(self.training_data):,}")
        print(f"   Fraud transactions: {self.training_data['is_fraud'].sum():,}")
        print(f"   Fraud rate: {self.training_data['is_fraud'].mean()*100:.2f}%")
        print(f"   Synthetic users: {self.training_data['is_synthetic_user'].sum():,}")
        print(f"   Features generated: {len(self.training_data.columns)}")
        
        return self.training_data
    
    def engineer_advanced_features(self, data: pd.DataFrame = None):
        """Create 150+ advanced features for fraud detection."""
        
        print("\n⚙️ PHASE 2: ADVANCED FEATURE ENGINEERING")
        print("=" * 50)
        
        # Use provided data or generated data
        if data is not None:
            self.training_data = data
        elif self.training_data is None:
            raise ValueError("No data available. Generate data first or provide data parameter.")
        
        # Initialize feature engineer
        self.feature_engineer = AdvancedFeatureEngineer()
        
        # Create advanced features
        print("🔧 Creating 150+ advanced features...")
        self.feature_data = self.feature_engineer.create_advanced_features(self.training_data)
        
        # Feature analysis
        feature_columns = [col for col in self.feature_data.columns if col not in [
            'transaction_id', 'user_id', 'timestamp', 'merchant_name', 'merchant_id',
            'device_id', 'user_agent', 'pre_transaction_events', 'is_fraud', 'is_synthetic_user'
        ]]
        
        print(f"\n📊 Feature Engineering Summary:")
        print(f"   Total features created: {len(feature_columns)}")
        print(f"   Cognitive features: {len([col for col in feature_columns if 'cognitive' in col or 'decision' in col])}")
        print(f"   Behavioral features: {len([col for col in feature_columns if 'behavioral' in col or 'typing' in col])}")
        print(f"   Network features: {len([col for col in feature_columns if 'network' in col or 'ip_' in col])}")
        print(f"   Temporal features: {len([col for col in feature_columns if 'hour' in col or 'day' in col or 'time' in col])}")
        print(f"   Synthetic features: {len([col for col in feature_columns if 'synthetic' in col or 'ai_generation' in col])}")
        
        return self.feature_data
    
    def train_advanced_models(self, feature_data: pd.DataFrame = None):
        """Train the advanced ensemble model system."""
        
        print("\n🤖 PHASE 3: ADVANCED MODEL TRAINING")
        print("=" * 50)
        
        # Use provided data or feature-engineered data
        if feature_data is not None:
            self.feature_data = feature_data
        elif self.feature_data is None:
            raise ValueError("No feature data available. Engineer features first or provide data parameter.")
        
        # Prepare training data
        feature_columns = [col for col in self.feature_data.columns if col not in [
            'transaction_id', 'user_id', 'timestamp', 'merchant_name', 'merchant_id',
            'device_id', 'user_agent', 'pre_transaction_events', 'is_fraud', 'is_synthetic_user',
            'datetime'
        ]]
        
        X = self.feature_data[feature_columns]
        y = self.feature_data['is_fraud']
        
        print(f"📊 Training data prepared:")
        print(f"   Features: {X.shape[1]}")
        print(f"   Samples: {X.shape[0]:,}")
        print(f"   Fraud rate: {y.mean()*100:.2f}%")
        
        # Initialize ensemble model
        self.ensemble_model = AdvancedEnsembleSystem(
            random_state=self.config['model_training']['random_state']
        )
        
        # Train ensemble
        print("🎯 Training advanced ensemble models...")
        self.model_results = self.ensemble_model.train_ensemble(
            X, y, validation_split=self.config['model_training']['validation_split']
        )
        
        # Save trained model
        models_dir = 'models'
        os.makedirs(models_dir, exist_ok=True)
        model_filepath = os.path.join(models_dir, f'advanced_ensemble_{datetime.now().strftime("%Y%m%d_%H%M%S")}.joblib')
        self.ensemble_model.save_model(model_filepath)
        
        # Display results
        print(f"\n🎯 Model Training Summary:")
        print(f"   Ensemble AUC: {self.model_results['ensemble_auc']:.4f}")
        print(f"   Ensemble Accuracy: {self.model_results['ensemble_accuracy']:.4f}")
        print(f"   Best Individual AUC: {max([perf['auc'] for perf in self.model_results['individual_performance'].values()]):.4f}")
        print(f"   Model saved to: {model_filepath}")
        
        # Print detailed report
        report = self.ensemble_model.generate_model_report(self.model_results)
        print(f"\n{report}")
        
        return self.model_results
    
    def start_realtime_processing(self, max_workers: int = None):
        """Start the real-time processing system."""
        
        print("\n⚡ PHASE 4: REAL-TIME PROCESSING SYSTEM")
        print("=" * 50)
        
        if self.ensemble_model is None:
            raise ValueError("No trained model available. Train models first.")
        
        if self.feature_engineer is None:
            raise ValueError("No feature engineer available. Engineer features first.")
        
        # Use config value if not specified
        max_workers = max_workers or self.config['real_time_processing']['max_workers']
        
        # Initialize real-time processor
        self.realtime_processor = RealTimeProcessor(
            ensemble_model=self.ensemble_model,
            feature_engineer=self.feature_engineer,
            max_workers=max_workers
        )
        
        # Start processing
        self.realtime_processor.start_processing()
        
        print(f"✅ Real-time processing system started with {max_workers} workers")
        print(f"🎯 Target processing time: <{self.config['real_time_processing']['target_processing_time_ms']}ms")
        
        return self.realtime_processor
    
    def process_live_transaction(self, transaction_data: dict):
        """Process a single transaction in real-time."""
        
        if self.realtime_processor is None:
            raise ValueError("Real-time processor not started. Start real-time processing first.")
        
        # Process transaction
        alert = self.realtime_processor.process_transaction(transaction_data)
        
        return alert
    
    def simulate_transaction_stream(self, num_transactions: int = 100, 
                                  transactions_per_second: float = 10):
        """Simulate a stream of transactions for testing."""
        
        print(f"\n🌊 SIMULATING TRANSACTION STREAM")
        print(f"   Transactions: {num_transactions}")
        print(f"   Rate: {transactions_per_second} TPS")
        print("-" * 40)
        
        if self.realtime_processor is None:
            raise ValueError("Real-time processor not started. Start real-time processing first.")
        
        if self.data_generator is None:
            self.data_generator = AdvancedDataGenerator()
        
        # Generate test transactions
        test_data = self.data_generator.generate_advanced_transactions(
            num_transactions=num_transactions, fraud_rate=0.1
        )
        
        alerts = []
        processing_times = []
        
        print("Processing transactions...")
        for i, (_, transaction) in enumerate(test_data.iterrows()):
            start_time = time.time()
            
            # Convert to dictionary
            transaction_dict = transaction.to_dict()
            
            # Process transaction
            alert = self.realtime_processor.process_transaction(transaction_dict)
            alerts.append(alert)
            
            processing_time = (time.time() - start_time) * 1000
            processing_times.append(processing_time)
            
            # Print progress
            if (i + 1) % 10 == 0:
                avg_time = np.mean(processing_times[-10:])
                print(f"   Processed {i+1:3d}/{num_transactions} - Avg time: {avg_time:.1f}ms")
            
            # Maintain transaction rate
            sleep_time = (1.0 / transactions_per_second) - (time.time() - start_time)
            if sleep_time > 0:
                time.sleep(sleep_time)
        
        # Analysis
        fraud_alerts = [a for a in alerts if a.risk_level in ['HIGH', 'CRITICAL']]
        actual_fraud = test_data['is_fraud'].sum()
        
        print(f"\n📊 Stream Processing Results:")
        print(f"   Total transactions processed: {len(alerts)}")
        print(f"   Average processing time: {np.mean(processing_times):.2f}ms")
        print(f"   Max processing time: {max(processing_times):.2f}ms")
        print(f"   Sub-25ms achievement: {(np.array(processing_times) < 25).mean()*100:.1f}%")
        print(f"   Fraud alerts generated: {len(fraud_alerts)}")
        print(f"   Actual fraud transactions: {actual_fraud}")
        print(f"   Alert precision: {len(fraud_alerts)/max(len(alerts), 1)*100:.1f}%")
        
        return alerts
    
    def get_system_status(self):
        """Get comprehensive system status."""
        
        status = {
            'data_generator': self.data_generator is not None,
            'feature_engineer': self.feature_engineer is not None,
            'ensemble_model': self.ensemble_model is not None,
            'realtime_processor': self.realtime_processor is not None,
            'training_data_available': self.training_data is not None,
            'feature_data_available': self.feature_data is not None,
            'model_trained': self.model_results is not None
        }
        
        if self.realtime_processor:
            status['performance_metrics'] = self.realtime_processor.get_performance_summary()
        
        return status
    
    def run_complete_demo(self, num_transactions: int = 5000):
        """Run a complete demonstration of the system."""
        
        print("🚀 RUNNING COMPLETE ADVANCED FRAUD DETECTION DEMO")
        print("=" * 60)
        
        # Phase 1: Generate data
        self.generate_advanced_data(num_transactions=num_transactions)
        
        # Phase 2: Engineer features
        self.engineer_advanced_features()
        
        # Phase 3: Train models
        self.train_advanced_models()
        
        # Phase 4: Start real-time processing
        self.start_realtime_processing()
        
        # Phase 5: Simulate transaction stream
        print("\n🌊 PHASE 5: LIVE TRANSACTION SIMULATION")
        print("=" * 50)
        alerts = self.simulate_transaction_stream(num_transactions=50, transactions_per_second=5)
        
        # Final summary
        status = self.get_system_status()
        
        print(f"\n🎯 COMPLETE SYSTEM DEMO SUMMARY")
        print("=" * 40)
        print(f"✅ Data Generation: {status['data_generator']}")
        print(f"✅ Feature Engineering: {status['feature_engineer']} ({len(self.feature_data.columns) if self.feature_data is not None else 0} features)")
        print(f"✅ Model Training: {status['model_trained']} (AUC: {self.model_results['ensemble_auc']:.4f})")
        print(f"✅ Real-time Processing: {status['realtime_processor']}")
        
        if 'performance_metrics' in status:
            perf = status['performance_metrics']
            print(f"📊 Processing Performance:")
            print(f"   Average time: {perf['average_processing_time_ms']:.2f}ms")
            print(f"   Sub-25ms target: {perf['performance_target_achievement']['sub_25ms_target']}")
            print(f"   Fraud detection rate: {perf['fraud_detection_rate_percent']:.1f}%")
        
        print("\n🎉 ADVANCED FRAUD DETECTION SYSTEM DEMO COMPLETE!")
        
        return {
            'status': status,
            'alerts': alerts,
            'model_results': self.model_results
        }

def main():
    """Main application entry point."""
    
    parser = argparse.ArgumentParser(description='Advanced Fraud Detection System')
    parser.add_argument('--mode', choices=['demo', 'generate-data', 'train-models', 'realtime'], 
                       default='demo', help='Operation mode')
    parser.add_argument('--num-transactions', type=int, default=5000, 
                       help='Number of transactions to generate')
    parser.add_argument('--fraud-rate', type=float, default=0.05, 
                       help='Fraud rate for data generation')
    parser.add_argument('--workers', type=int, default=4, 
                       help='Number of workers for real-time processing')
    
    args = parser.parse_args()
    
    # Initialize system
    config = {
        'data_generation': {
            'num_transactions': args.num_transactions,
            'fraud_rate': args.fraud_rate
        },
        'real_time_processing': {
            'max_workers': args.workers
        }
    }
    
    system = AdvancedFraudDetectionSystem(config)
    
    if args.mode == 'demo':
        # Run complete demonstration
        system.run_complete_demo(num_transactions=args.num_transactions)
        
    elif args.mode == 'generate-data':
        # Just generate data
        system.generate_advanced_data(num_transactions=args.num_transactions, 
                                     fraud_rate=args.fraud_rate)
        
    elif args.mode == 'train-models':
        # Generate data, engineer features, and train models
        system.generate_advanced_data(num_transactions=args.num_transactions)
        system.engineer_advanced_features()
        system.train_advanced_models()
        
    elif args.mode == 'realtime':
        # Load existing model and start real-time processing
        print("Real-time mode requires pre-trained models. Run 'train-models' mode first.")

if __name__ == "__main__":
    main()
