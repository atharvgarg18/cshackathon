"""
Simplified Advanced Data Generator for Demo
==========================================

A simplified version that works with basic dependencies.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class AdvancedDataGenerator:
    """Simplified advanced data generator for demo purposes."""
    
    def __init__(self, seed=42):
        """Initialize the generator."""
        np.random.seed(seed)
        self.seed = seed
    
    def generate_advanced_transactions(self, num_transactions=1000, fraud_rate=0.05):
        """Generate advanced transaction data with cognitive patterns."""
        
        # Basic transaction data
        data = {
            'transaction_id': [f'TXN_{i:06d}' for i in range(num_transactions)],
            'user_id': [f'USER_{i:04d}' for i in np.random.randint(1, 500, num_transactions)],
            'amount': np.random.lognormal(4, 1.5, num_transactions),
            'merchant_name': [f'Merchant_{i}' for i in np.random.randint(1, 100, num_transactions)],
            'merchant_category': np.random.choice(['grocery', 'gas', 'restaurant', 'retail', 'online', 'pharmacy'], num_transactions),
            'timestamp': [datetime.now() - timedelta(minutes=i) for i in range(num_transactions)],
        }
        
        # Create fraud labels
        is_fraud = np.random.choice([0, 1], num_transactions, p=[1-fraud_rate, fraud_rate])
        
        # Add cognitive features
        data['cognitive_risk_score'] = np.random.beta(2, 8, num_transactions)  # Most scores low
        data['network_risk_score'] = np.random.beta(1.5, 6, num_transactions)
        data['synthetic_risk_score'] = np.random.beta(1, 10, num_transactions)
        data['decision_latency_seconds'] = np.random.lognormal(1, 0.5, num_transactions)
        data['confidence_level'] = np.random.beta(8, 2, num_transactions)
        
        # Make fraud transactions more suspicious
        for i in range(num_transactions):
            if is_fraud[i]:
                data['amount'][i] *= np.random.uniform(2, 10)
                data['cognitive_risk_score'][i] = np.random.beta(8, 2)  # Higher risk
                data['network_risk_score'][i] = np.random.beta(6, 2)
                data['synthetic_risk_score'][i] = np.random.beta(4, 3)
                data['decision_latency_seconds'][i] *= np.random.uniform(0.1, 0.5)  # Faster decisions
                data['confidence_level'][i] = np.random.beta(2, 8)  # Lower confidence
        
        df = pd.DataFrame(data)
        df['is_fraud'] = is_fraud
        
        return df
