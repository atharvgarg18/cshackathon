"""
Main Application Runner for Fraud Detection System
This script provides command-line interface to run different components
"""

import argparse
import sys
import os

# Add src directory to path
sys.path.append('src')

def main():
    parser = argparse.ArgumentParser(description='AI Fraud Detection System')
    parser.add_argument('--component', choices=['generate-data', 'train-models', 'monitor', 'dashboard'], 
                       required=True, help='Component to run')
    parser.add_argument('--num-transactions', type=int, default=25000, 
                       help='Number of transactions to generate')
    parser.add_argument('--fraud-rate', type=float, default=0.05, 
                       help='Fraud rate for data generation')
    
    args = parser.parse_args()
    
    if args.component == 'generate-data':
        print("Generating transaction data...")
        from src.data_generator import TransactionGenerator
        
        generator = TransactionGenerator()
        df, profiles = generator.generate_transaction_dataset(
            num_users=500,
            num_transactions=args.num_transactions,
            fraud_rate=args.fraud_rate
        )
        
        # Save data
        os.makedirs('data', exist_ok=True)
        df.to_csv('data/transactions.csv', index=False)
        print(f"Data saved to data/transactions.csv")
        
    elif args.component == 'train-models':
        print("Training fraud detection models...")
        from src.feature_engineering import FeatureEngineer
        from src.models import FraudDetectionModels
        import pandas as pd
        
        # Load data
        df = pd.read_csv('data/transactions.csv')
        
        # Engineer features
        fe = FeatureEngineer()
        df_engineered = fe.engineer_features(df, fit=True)
        
        # Train models
        models = FraudDetectionModels()
        results, ensemble_results = models.train_all_models(df_engineered)
        
        # Save models
        models.save_models()
        print("Models trained and saved successfully!")
        
    elif args.component == 'monitor':
        print("Starting real-time fraud monitoring...")
        from src.real_time_monitor import TransactionMonitor
        import time
        
        monitor = TransactionMonitor()
        monitor.start_monitoring()
        
        try:
            # Simulate transaction stream
            monitor.simulate_transaction_stream(num_transactions=100, delay=1.0)
            
            # Keep monitoring
            while True:
                time.sleep(10)
                stats = monitor.get_statistics()
                print(f"Processed: {stats['total_transactions']}, Flagged: {stats['flagged_transactions']}")
                
        except KeyboardInterrupt:
            print("Stopping monitoring...")
            monitor.stop_monitoring()
            
    elif args.component == 'dashboard':
        print("Launching fraud detection dashboard...")
        import subprocess
        subprocess.run(['streamlit', 'run', 'dashboard/fraud_dashboard.py'])

if __name__ == "__main__":
    main()
