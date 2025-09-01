#!/usr/bin/env python3
"""
Setup script for Fraud Detection System
Installs dependencies and initializes the system
"""

import subprocess
import sys
import os

def install_requirements():
    """Install required Python packages"""
    print("Installing Python dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False
    return True

def create_directories():
    """Create necessary directories"""
    print("Creating project directories...")
    dirs = ["data", "models", "logs"]
    
    for dir_name in dirs:
        os.makedirs(dir_name, exist_ok=True)
        print(f"✅ Created directory: {dir_name}")

def generate_sample_data():
    """Generate initial sample data"""
    print("Generating sample transaction data...")
    try:
        from src.data_generator import TransactionGenerator
        
        generator = TransactionGenerator()
        df, profiles = generator.generate_transaction_dataset(
            num_users=200,
            num_transactions=10000,
            fraud_rate=0.05
        )
        
        df.to_csv('data/transactions.csv', index=False)
        print("✅ Sample data generated and saved!")
        return True
    except Exception as e:
        print(f"❌ Error generating data: {e}")
        return False

def train_initial_models():
    """Train initial fraud detection models"""
    print("Training initial models...")
    try:
        from src.feature_engineering import FeatureEngineer
        from src.models import FraudDetectionModels
        import pandas as pd
        
        # Load data
        df = pd.read_csv('data/transactions.csv')
        
        # Engineer features
        fe = FeatureEngineer()
        df_engineered = fe.engineer_features(df, fit=True)
        df_engineered.to_csv('data/transactions_engineered.csv', index=False)
        
        # Train models
        models = FraudDetectionModels()
        results, ensemble_results = models.train_all_models(df_engineered, optimize_hyperparameters=False)
        
        # Save models
        models.save_models()
        print("✅ Models trained and saved successfully!")
        return True
    except Exception as e:
        print(f"❌ Error training models: {e}")
        return False

def main():
    """Main setup function"""
    print("🔍 Setting up AI Fraud Detection System")
    print("=" * 50)
    
    # Install dependencies
    if not install_requirements():
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Generate sample data
    if not generate_sample_data():
        print("⚠️ Warning: Could not generate sample data. You may need to run manually.")
    
    # Train initial models
    if not train_initial_models():
        print("⚠️ Warning: Could not train initial models. You may need to run manually.")
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Launch dashboard: python main.py --component dashboard")
    print("2. Start monitoring: python main.py --component monitor") 
    print("3. Explore analysis: jupyter notebook notebooks/fraud_detection_analysis.ipynb")
    print("\n📖 See README.md for detailed usage instructions")

if __name__ == "__main__":
    main()
