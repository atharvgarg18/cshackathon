"""
Transaction Data Generator for Fraud Detection
Generates realistic transaction data with both normal and fraudulent patterns
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
from faker import Faker
import json

class TransactionGenerator:
    def __init__(self, seed=42):
        """Initialize the transaction generator with configurable parameters"""
        np.random.seed(seed)
        random.seed(seed)
        self.fake = Faker()
        Faker.seed(seed)
        
        # Define merchant categories and their typical transaction ranges
        self.merchant_categories = {
            'grocery': {'min_amount': 10, 'max_amount': 300, 'frequency': 0.3},
            'gas_station': {'min_amount': 20, 'max_amount': 150, 'frequency': 0.15},
            'restaurant': {'min_amount': 15, 'max_amount': 200, 'frequency': 0.2},
            'retail': {'min_amount': 25, 'max_amount': 500, 'frequency': 0.15},
            'online': {'min_amount': 10, 'max_amount': 1000, 'frequency': 0.1},
            'atm': {'min_amount': 20, 'max_amount': 500, 'frequency': 0.1}
        }
        
        # Define geographic regions
        self.regions = {
            'US_East': {'cities': ['New York', 'Boston', 'Miami', 'Atlanta'], 'timezone_offset': -5},
            'US_West': {'cities': ['Los Angeles', 'San Francisco', 'Seattle', 'Las Vegas'], 'timezone_offset': -8},
            'US_Central': {'cities': ['Chicago', 'Dallas', 'Houston', 'Denver'], 'timezone_offset': -6},
            'International': {'cities': ['London', 'Paris', 'Tokyo', 'Sydney'], 'timezone_offset': 0}
        }
        
        # Fraud patterns
        self.fraud_patterns = {
            'unusual_amount': 0.3,  # 30% of fraud involves unusual amounts
            'rapid_succession': 0.25,  # 25% involves rapid transactions
            'geographic_anomaly': 0.2,  # 20% involves geographic inconsistencies
            'unusual_merchant': 0.15,  # 15% involves unusual merchant types
            'time_anomaly': 0.1  # 10% involves unusual timing
        }

    def generate_user_profile(self, user_id):
        """Generate a user profile with spending habits"""
        profile = {
            'user_id': user_id,
            'name': self.fake.name(),
            'email': self.fake.email(),
            'phone': self.fake.phone_number(),
            'address': self.fake.address(),
            'primary_region': random.choice(list(self.regions.keys())),
            'avg_daily_transactions': np.random.poisson(5) + 1,
            'avg_transaction_amount': np.random.normal(100, 50),
            'preferred_merchants': random.sample(list(self.merchant_categories.keys()), 
                                               random.randint(2, 4)),
            'account_age_days': random.randint(30, 3650),
            'credit_limit': random.randint(1000, 50000)
        }
        return profile

    def generate_normal_transaction(self, user_profile, base_time):
        """Generate a normal transaction based on user profile"""
        # Select merchant category based on user preferences
        merchant_category = random.choice(user_profile['preferred_merchants'])
        merchant_info = self.merchant_categories[merchant_category]
        
        # Generate amount within normal range for this merchant type
        amount = np.random.uniform(merchant_info['min_amount'], 
                                 min(merchant_info['max_amount'], 
                                     user_profile['avg_transaction_amount'] * 2))
        
        # Select location (usually in user's primary region)
        region = user_profile['primary_region']
        if random.random() < 0.1:  # 10% chance of traveling
            region = random.choice(list(self.regions.keys()))
        
        city = random.choice(self.regions[region]['cities'])
        
        # Generate timestamp with some variation
        time_variation = timedelta(hours=random.randint(-12, 12))
        transaction_time = base_time + time_variation
        
        transaction = {
            'transaction_id': self.fake.uuid4(),
            'user_id': user_profile['user_id'],
            'amount': round(amount, 2),
            'merchant_category': merchant_category,
            'merchant_name': f"{merchant_category.title()} Store {random.randint(1, 999)}",
            'location': city,
            'region': region,
            'timestamp': transaction_time,
            'is_weekend': transaction_time.weekday() >= 5,
            'hour_of_day': transaction_time.hour,
            'is_fraud': 0
        }
        
        return transaction

    def generate_fraudulent_transaction(self, user_profile, base_time, pattern_type):
        """Generate a fraudulent transaction based on specific fraud patterns"""
        transaction = self.generate_normal_transaction(user_profile, base_time)
        transaction['is_fraud'] = 1
        
        if pattern_type == 'unusual_amount':
            # Significantly higher amount than usual
            transaction['amount'] = user_profile['avg_transaction_amount'] * random.uniform(5, 20)
            
        elif pattern_type == 'rapid_succession':
            # Transaction in rapid succession (within minutes)
            transaction['timestamp'] = base_time + timedelta(minutes=random.randint(1, 30))
            
        elif pattern_type == 'geographic_anomaly':
            # Transaction in unusual location
            transaction['region'] = 'International'
            transaction['location'] = random.choice(self.regions['International']['cities'])
            
        elif pattern_type == 'unusual_merchant':
            # Unusual merchant category for this user
            unusual_categories = [cat for cat in self.merchant_categories.keys() 
                                if cat not in user_profile['preferred_merchants']]
            if unusual_categories:
                transaction['merchant_category'] = random.choice(unusual_categories)
                
        elif pattern_type == 'time_anomaly':
            # Transaction at unusual time (very late night/early morning)
            unusual_hour = random.choice([2, 3, 4, 5])
            transaction_time = base_time.replace(hour=unusual_hour, minute=random.randint(0, 59))
            transaction['timestamp'] = transaction_time
            transaction['hour_of_day'] = unusual_hour
        
        return transaction

    def generate_transaction_dataset(self, num_users=1000, num_transactions=50000, fraud_rate=0.05):
        """Generate a complete dataset with normal and fraudulent transactions"""
        
        print(f"Generating dataset with {num_users} users and {num_transactions} transactions...")
        
        # Generate user profiles
        user_profiles = {}
        for i in range(num_users):
            user_id = f"USER_{i:06d}"
            user_profiles[user_id] = self.generate_user_profile(user_id)
        
        transactions = []
        num_fraud_transactions = int(num_transactions * fraud_rate)
        num_normal_transactions = num_transactions - num_fraud_transactions
        
        # Generate normal transactions
        print(f"Generating {num_normal_transactions} normal transactions...")
        for i in range(num_normal_transactions):
            user_id = random.choice(list(user_profiles.keys()))
            user_profile = user_profiles[user_id]
            base_time = self.fake.date_time_between(start_date='-1y', end_date='now')
            
            transaction = self.generate_normal_transaction(user_profile, base_time)
            transactions.append(transaction)
        
        # Generate fraudulent transactions
        print(f"Generating {num_fraud_transactions} fraudulent transactions...")
        for i in range(num_fraud_transactions):
            user_id = random.choice(list(user_profiles.keys()))
            user_profile = user_profiles[user_id]
            base_time = self.fake.date_time_between(start_date='-1y', end_date='now')
            
            # Choose fraud pattern
            pattern_type = np.random.choice(list(self.fraud_patterns.keys()), 
                                          p=list(self.fraud_patterns.values()))
            
            transaction = self.generate_fraudulent_transaction(user_profile, base_time, pattern_type)
            transactions.append(transaction)
        
        # Convert to DataFrame and add additional features
        df = pd.DataFrame(transactions)
        df = self.add_derived_features(df)
        
        # Shuffle the dataset
        df = df.sample(frac=1).reset_index(drop=True)
        
        print(f"Dataset generated successfully!")
        print(f"Total transactions: {len(df)}")
        print(f"Fraud transactions: {df['is_fraud'].sum()}")
        print(f"Fraud rate: {df['is_fraud'].mean():.2%}")
        
        return df, user_profiles

    def add_derived_features(self, df):
        """Add derived features for better fraud detection"""
        
        # Sort by user and timestamp
        df = df.sort_values(['user_id', 'timestamp']).reset_index(drop=True)
        
        # Time-based features
        df['day_of_week'] = pd.to_datetime(df['timestamp']).dt.dayofweek
        df['month'] = pd.to_datetime(df['timestamp']).dt.month
        
        # User-based aggregations (using expanding window to avoid data leakage)
        df['user_transaction_count'] = df.groupby('user_id').cumcount() + 1
        df['user_total_amount'] = df.groupby('user_id')['amount'].expanding().sum().values
        df['user_avg_amount'] = df.groupby('user_id')['amount'].expanding().mean().values
        
        # Time since last transaction
        df['time_since_last'] = df.groupby('user_id')['timestamp'].diff().dt.total_seconds().fillna(0)
        
        # Amount deviation from user average
        df['amount_deviation'] = abs(df['amount'] - df['user_avg_amount']) / (df['user_avg_amount'] + 1)
        
        # Location consistency
        df['location_consistency'] = df.groupby('user_id')['region'].transform(
            lambda x: (x == x.mode().iloc[0] if not x.mode().empty else False).astype(int)
        )
        
        return df

if __name__ == "__main__":
    # Generate sample dataset
    generator = TransactionGenerator()
    df, profiles = generator.generate_transaction_dataset(
        num_users=500, 
        num_transactions=25000, 
        fraud_rate=0.05
    )
    
    # Save to files
    df.to_csv('../data/transactions.csv', index=False)
    
    # Save user profiles
    with open('../data/user_profiles.json', 'w') as f:
        json.dump(profiles, f, indent=2, default=str)
    
    print("Data saved to ../data/ directory")
