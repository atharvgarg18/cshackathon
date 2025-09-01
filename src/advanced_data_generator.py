"""
Advanced Data Generation System with Cognitive Behavioral Patterns
================================================================

This module generates realistic transaction data with sophisticated fraud patterns
including cognitive behavioral indicators, biometric simulations, and synthetic
identity detection capabilities.
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
from faker import Faker
import json
import uuid
from typing import Dict, List, Tuple, Optional
import warnings
warnings.filterwarnings('ignore')

class AdvancedDataGenerator:
    """
    Advanced transaction data generator with cognitive behavioral modeling,
    biometric simulation, and synthetic identity detection capabilities.
    """
    
    def __init__(self, seed: int = 42):
        """Initialize the advanced data generator."""
        self.fake = Faker()
        Faker.seed(seed)
        np.random.seed(seed)
        random.seed(seed)
        
        # Cognitive behavioral parameters
        self.decision_latency_ranges = {
            'fast': (0.5, 2.0),      # Quick decisions (seconds)
            'normal': (2.0, 8.0),    # Normal decision time
            'slow': (8.0, 30.0),     # Hesitant decisions
            'suspicious': (30.0, 120.0)  # Very long hesitation
        }
        
        # Biometric simulation parameters
        self.keystroke_patterns = {
            'typing_speed': (150, 350),    # Words per minute
            'rhythm_variance': (0.1, 0.4),  # Typing rhythm consistency
            'pressure_variance': (0.05, 0.3)  # Key pressure variation
        }
        
        # Device fingerprinting patterns
        self.device_patterns = {
            'screen_resolution': ['1920x1080', '1366x768', '1440x900', '1536x864'],
            'user_agents': [
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
                'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
            ],
            'languages': ['en-US', 'en-GB', 'es-ES', 'fr-FR', 'de-DE']
        }
        
        # Merchant categories for realistic transactions
        self.merchant_categories = {
            'grocery': {'risk': 0.1, 'avg_amount': 75, 'frequency': 'high'},
            'gas_station': {'risk': 0.15, 'avg_amount': 45, 'frequency': 'medium'},
            'restaurant': {'risk': 0.2, 'avg_amount': 35, 'frequency': 'high'},
            'online_retail': {'risk': 0.25, 'avg_amount': 120, 'frequency': 'medium'},
            'electronics': {'risk': 0.4, 'avg_amount': 350, 'frequency': 'low'},
            'luxury_goods': {'risk': 0.6, 'avg_amount': 800, 'frequency': 'very_low'},
            'gambling': {'risk': 0.8, 'avg_amount': 200, 'frequency': 'low'},
            'cryptocurrency': {'risk': 0.9, 'avg_amount': 1000, 'frequency': 'very_low'}
        }
        
    def generate_user_profile(self, user_id: str) -> Dict:
        """Generate a comprehensive user profile with behavioral characteristics."""
        profile = {
            'user_id': user_id,
            'name': self.fake.name(),
            'email': self.fake.email(),
            'phone': self.fake.phone_number(),
            'address': self.fake.address(),
            'created_date': self.fake.date_between(start_date='-2y', end_date='today'),
            
            # Financial profile
            'income_level': random.choice(['low', 'medium', 'high', 'very_high']),
            'credit_score': random.randint(300, 850),
            'account_age_days': random.randint(30, 1460),
            
            # Behavioral characteristics
            'spending_personality': random.choice(['conservative', 'moderate', 'aggressive']),
            'tech_savviness': random.choice(['low', 'medium', 'high']),
            'fraud_risk_category': random.choice(['low', 'medium', 'high']),
            
            # Cognitive patterns
            'decision_style': random.choice(['fast', 'normal', 'slow']),
            'stress_tolerance': random.uniform(0.1, 1.0),
            'routine_adherence': random.uniform(0.3, 0.9),
            
            # Biometric patterns (simulated)
            'typing_speed_wpm': random.randint(150, 350),
            'typing_rhythm_consistency': random.uniform(0.7, 0.95),
            'mouse_movement_speed': random.uniform(0.5, 2.0),
            'click_pressure_variance': random.uniform(0.05, 0.3),
            
            # Device preferences
            'preferred_device': random.choice(['mobile', 'desktop', 'tablet']),
            'os_preference': random.choice(['windows', 'macos', 'android', 'ios']),
            'browser_preference': random.choice(['chrome', 'firefox', 'safari', 'edge']),
            
            # Geographic patterns
            'home_country': self.fake.country_code(),
            'home_timezone': random.choice(['UTC-8', 'UTC-5', 'UTC+0', 'UTC+1', 'UTC+8']),
            'travel_frequency': random.choice(['never', 'rare', 'occasional', 'frequent']),
            
            # Transaction patterns
            'avg_transaction_amount': random.uniform(25, 500),
            'transaction_frequency': random.choice(['low', 'medium', 'high']),
            'preferred_merchants': random.sample(list(self.merchant_categories.keys()), 
                                               random.randint(3, 6)),
            
            # Risk indicators
            'suspicious_activity_history': random.choice([True, False]),
            'account_takeover_attempts': random.randint(0, 3),
            'failed_login_attempts': random.randint(0, 10)
        }
        
        return profile
    
    def generate_cognitive_behavioral_data(self, user_profile: Dict, is_fraudulent: bool = False) -> Dict:
        """Generate cognitive and behavioral data for a transaction."""
        
        # Base decision latency based on user profile
        base_style = user_profile['decision_style']
        base_range = self.decision_latency_ranges[base_style]
        
        if is_fraudulent:
            # Fraudulent transactions often show hesitation or unusual speed
            if random.random() < 0.6:  # 60% show hesitation
                decision_latency = random.uniform(15.0, 60.0)
                confidence_level = random.uniform(0.2, 0.6)
            else:  # 40% are unusually fast (automated)
                decision_latency = random.uniform(0.1, 1.0)
                confidence_level = random.uniform(0.1, 0.4)
        else:
            decision_latency = random.uniform(base_range[0], base_range[1])
            confidence_level = random.uniform(0.6, 0.9)
        
        # Keystroke dynamics (simulated)
        base_typing_speed = user_profile['typing_speed_wpm']
        if is_fraudulent:
            # Fraudsters might type differently
            typing_speed = base_typing_speed * random.uniform(0.5, 1.5)
            rhythm_consistency = random.uniform(0.3, 0.7)
        else:
            typing_speed = base_typing_speed * random.uniform(0.9, 1.1)
            rhythm_consistency = user_profile['typing_rhythm_consistency']
        
        # Mouse movement patterns
        if is_fraudulent:
            mouse_movement_entropy = random.uniform(0.1, 0.4)  # More erratic
            click_precision = random.uniform(0.3, 0.7)
        else:
            mouse_movement_entropy = random.uniform(0.6, 0.9)  # More natural
            click_precision = random.uniform(0.7, 0.95)
        
        # Stress indicators
        stress_level = random.uniform(0.0, 1.0)
        if is_fraudulent:
            stress_level = max(stress_level, random.uniform(0.6, 0.9))
        
        return {
            'decision_latency_seconds': round(decision_latency, 2),
            'confidence_level': round(confidence_level, 3),
            'typing_speed_wpm': round(typing_speed, 1),
            'typing_rhythm_consistency': round(rhythm_consistency, 3),
            'keystroke_dynamics_score': round(random.uniform(0.1, 1.0), 3),
            'mouse_movement_entropy': round(mouse_movement_entropy, 3),
            'click_precision': round(click_precision, 3),
            'stress_level_indicator': round(stress_level, 3),
            'cognitive_load_score': round(random.uniform(0.1, 1.0), 3),
            'attention_focus_score': round(random.uniform(0.3, 1.0), 3)
        }
    
    def generate_device_fingerprint(self, user_profile: Dict, is_fraudulent: bool = False) -> Dict:
        """Generate device fingerprinting data."""
        
        if is_fraudulent and random.random() < 0.4:  # 40% of fraud uses different device
            # Suspicious device characteristics
            screen_resolution = random.choice(self.device_patterns['screen_resolution'])
            user_agent = random.choice(self.device_patterns['user_agents'])
            language = random.choice(self.device_patterns['languages'])
            timezone_offset = random.choice(['-12', '-8', '-5', '0', '+1', '+8', '+12'])
        else:
            # User's typical device
            screen_resolution = random.choice(self.device_patterns['screen_resolution'])
            user_agent = self.device_patterns['user_agents'][0]  # Consistent choice
            language = 'en-US'  # User's primary language
            timezone_offset = user_profile['home_timezone'].replace('UTC', '')
        
        return {
            'device_id': str(uuid.uuid4()) if is_fraudulent else f"device_{user_profile['user_id']}",
            'screen_resolution': screen_resolution,
            'user_agent': user_agent,
            'language': language,
            'timezone_offset': timezone_offset,
            'plugins_enabled': random.randint(5, 25),
            'cookies_enabled': random.choice([True, False]),
            'javascript_enabled': True,
            'canvas_fingerprint': str(random.randint(100000, 999999)),
            'webgl_fingerprint': str(random.randint(100000, 999999)),
            'audio_fingerprint': str(random.randint(100000, 999999))
        }
    
    def generate_network_analysis_data(self, user_profile: Dict, is_fraudulent: bool = False) -> Dict:
        """Generate network analysis and connection pattern data."""
        
        if is_fraudulent:
            # Suspicious network patterns
            ip_reputation_score = random.uniform(0.1, 0.4)
            vpn_probability = random.uniform(0.3, 0.8)
            proxy_indicators = random.randint(2, 8)
            geolocation_consistency = random.uniform(0.1, 0.5)
        else:
            # Normal network patterns
            ip_reputation_score = random.uniform(0.7, 0.95)
            vpn_probability = random.uniform(0.0, 0.2)
            proxy_indicators = random.randint(0, 2)
            geolocation_consistency = random.uniform(0.8, 0.95)
        
        return {
            'ip_address': self.fake.ipv4(),
            'ip_reputation_score': round(ip_reputation_score, 3),
            'vpn_probability': round(vpn_probability, 3),
            'proxy_indicators': proxy_indicators,
            'geolocation_consistency': round(geolocation_consistency, 3),
            'connection_speed_mbps': random.randint(10, 1000),
            'isp_provider': random.choice(['Comcast', 'Verizon', 'AT&T', 'Unknown']),
            'autonomous_system_number': random.randint(1000, 99999),
            'time_zone_consistency': random.choice([True, False]),
            'previous_connections_count': random.randint(1, 100)
        }
    
    def generate_transaction_sequence(self, user_profile: Dict, transaction_data: Dict) -> List[Dict]:
        """Generate pre-transaction behavior sequence for predictive analysis."""
        
        sequence = []
        is_fraudulent = transaction_data.get('is_fraud', False)
        
        # Generate 5-10 pre-transaction events
        num_events = random.randint(5, 10)
        base_time = datetime.strptime(transaction_data['timestamp'], '%Y-%m-%d %H:%M:%S')
        
        for i in range(num_events):
            event_time = base_time - timedelta(seconds=random.randint(30, 300))
            
            if is_fraudulent and i < 3:  # First few events show suspicious patterns
                event_type = random.choice(['account_lookup', 'balance_check', 'failed_authentication'])
                risk_score = random.uniform(0.6, 0.9)
            else:
                event_type = random.choice(['login', 'page_view', 'menu_navigation', 'balance_check'])
                risk_score = random.uniform(0.1, 0.4)
            
            sequence.append({
                'event_timestamp': event_time.strftime('%Y-%m-%d %H:%M:%S'),
                'event_type': event_type,
                'event_risk_score': round(risk_score, 3),
                'time_to_transaction_seconds': int((base_time - event_time).total_seconds())
            })
        
        return sorted(sequence, key=lambda x: x['event_timestamp'])
    
    def generate_synthetic_identity_indicators(self, user_profile: Dict, is_synthetic: bool = False) -> Dict:
        """Generate indicators for synthetic identity detection."""
        
        if is_synthetic:
            # AI-generated account indicators
            profile_completeness = random.uniform(0.3, 0.7)
            data_consistency_score = random.uniform(0.2, 0.6)
            behavioral_naturalness = random.uniform(0.1, 0.5)
            creation_pattern_anomaly = random.uniform(0.6, 0.9)
        else:
            # Real user indicators
            profile_completeness = random.uniform(0.7, 0.95)
            data_consistency_score = random.uniform(0.8, 0.95)
            behavioral_naturalness = random.uniform(0.7, 0.95)
            creation_pattern_anomaly = random.uniform(0.1, 0.3)
        
        return {
            'profile_completeness_score': round(profile_completeness, 3),
            'data_consistency_score': round(data_consistency_score, 3),
            'behavioral_naturalness_score': round(behavioral_naturalness, 3),
            'creation_pattern_anomaly': round(creation_pattern_anomaly, 3),
            'ai_generation_probability': round(random.uniform(0.0, 1.0), 3),
            'social_media_presence_score': round(random.uniform(0.0, 1.0), 3),
            'identity_verification_confidence': round(random.uniform(0.0, 1.0), 3)
        }
    
    def generate_advanced_transactions(self, num_transactions: int = 10000, 
                                     fraud_rate: float = 0.05) -> pd.DataFrame:
        """
        Generate advanced transaction dataset with cognitive behavioral patterns,
        biometric simulations, and synthetic identity detection capabilities.
        """
        
        print(f"🚀 Generating {num_transactions:,} advanced transactions with {fraud_rate*100:.1f}% fraud rate...")
        
        transactions = []
        
        # Generate user profiles
        num_users = min(1000, num_transactions // 10)
        user_profiles = {}
        
        print("👥 Creating user profiles with behavioral characteristics...")
        for i in range(num_users):
            user_id = f"user_{i:04d}"
            user_profiles[user_id] = self.generate_user_profile(user_id)
        
        print("💳 Generating transactions with advanced features...")
        
        for i in range(num_transactions):
            if i % 1000 == 0:
                print(f"   Progress: {i:,}/{num_transactions:,} transactions generated")
            
            # Select random user
            user_id = random.choice(list(user_profiles.keys()))
            user_profile = user_profiles[user_id]
            
            # Determine if this is a fraudulent transaction
            is_fraudulent = random.random() < fraud_rate
            is_synthetic_user = random.random() < 0.02  # 2% synthetic users
            
            # Basic transaction data
            merchant_category = random.choice(list(self.merchant_categories.keys()))
            merchant_info = self.merchant_categories[merchant_category]
            
            if is_fraudulent:
                # Fraudulent transactions often have unusual amounts
                amount = random.uniform(500, 5000) if random.random() < 0.6 else \
                        random.uniform(1, merchant_info['avg_amount'] * 0.5)
            else:
                # Normal transaction amounts
                amount = np.random.normal(merchant_info['avg_amount'], 
                                        merchant_info['avg_amount'] * 0.3)
                amount = max(1, amount)  # Ensure positive amount
            
            # Generate timestamp
            timestamp = self.fake.date_time_between(start_date='-1y', end_date='now')
            
            # Basic transaction structure
            transaction = {
                'transaction_id': f"txn_{i:06d}",
                'user_id': user_id,
                'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                'amount': round(amount, 2),
                'merchant_category': merchant_category,
                'merchant_name': self.fake.company(),
                'merchant_id': f"merchant_{random.randint(1000, 9999)}",
                'currency': 'USD',
                'payment_method': random.choice(['credit_card', 'debit_card', 'bank_transfer']),
                'channel': random.choice(['online', 'mobile', 'atm', 'pos']),
                'location_country': user_profile['home_country'],
                'location_city': self.fake.city(),
                'is_fraud': is_fraudulent,
                'is_synthetic_user': is_synthetic_user
            }
            
            # Generate cognitive behavioral data
            cognitive_data = self.generate_cognitive_behavioral_data(user_profile, is_fraudulent)
            transaction.update(cognitive_data)
            
            # Generate device fingerprint
            device_data = self.generate_device_fingerprint(user_profile, is_fraudulent)
            transaction.update(device_data)
            
            # Generate network analysis data
            network_data = self.generate_network_analysis_data(user_profile, is_fraudulent)
            transaction.update(network_data)
            
            # Generate synthetic identity indicators
            synthetic_data = self.generate_synthetic_identity_indicators(user_profile, is_synthetic_user)
            transaction.update(synthetic_data)
            
            # Generate transaction sequence for predictive analysis
            sequence_data = self.generate_transaction_sequence(user_profile, transaction)
            transaction['pre_transaction_events'] = json.dumps(sequence_data)
            
            transactions.append(transaction)
        
        print("📊 Converting to DataFrame and adding derived features...")
        
        # Convert to DataFrame
        df = pd.DataFrame(transactions)
        
        # Add derived features
        df['hour'] = pd.to_datetime(df['timestamp']).dt.hour
        df['day_of_week'] = pd.to_datetime(df['timestamp']).dt.dayofweek
        df['is_weekend'] = df['day_of_week'].isin([5, 6])
        df['is_night_transaction'] = df['hour'].isin([22, 23, 0, 1, 2, 3, 4, 5])
        
        # Risk scoring based on cognitive patterns
        df['cognitive_risk_score'] = (
            (1 - df['confidence_level']) * 0.3 +
            df['stress_level_indicator'] * 0.2 +
            (1 - df['typing_rhythm_consistency']) * 0.2 +
            (1 - df['click_precision']) * 0.15 +
            df['cognitive_load_score'] * 0.15
        )
        
        # Network risk scoring
        df['network_risk_score'] = (
            (1 - df['ip_reputation_score']) * 0.4 +
            df['vpn_probability'] * 0.3 +
            (df['proxy_indicators'] / 8.0) * 0.2 +
            (1 - df['geolocation_consistency']) * 0.1
        )
        
        # Synthetic identity risk scoring
        df['synthetic_risk_score'] = (
            (1 - df['profile_completeness_score']) * 0.25 +
            (1 - df['data_consistency_score']) * 0.25 +
            (1 - df['behavioral_naturalness_score']) * 0.25 +
            df['creation_pattern_anomaly'] * 0.25
        )
        
        print(f"✅ Successfully generated {len(df):,} advanced transactions!")
        print(f"📈 Fraud rate: {df['is_fraud'].mean()*100:.2f}%")
        print(f"🤖 Synthetic user rate: {df['is_synthetic_user'].mean()*100:.2f}%")
        print(f"🧠 Average cognitive risk score: {df['cognitive_risk_score'].mean():.3f}")
        print(f"🌐 Average network risk score: {df['network_risk_score'].mean():.3f}")
        print(f"🎭 Average synthetic risk score: {df['synthetic_risk_score'].mean():.3f}")
        
        return df

# Example usage and testing
if __name__ == "__main__":
    print("🚀 Testing Advanced Data Generation System...")
    
    # Initialize generator
    generator = AdvancedDataGenerator(seed=42)
    
    # Generate sample data
    df = generator.generate_advanced_transactions(num_transactions=5000, fraud_rate=0.05)
    
    # Display sample results
    print("\n📊 Sample Transaction Data:")
    print(df[['transaction_id', 'amount', 'is_fraud', 'cognitive_risk_score', 
              'network_risk_score', 'synthetic_risk_score']].head(10))
    
    print("\n🔍 Feature Summary:")
    print(f"Total features: {len(df.columns)}")
    print(f"Behavioral features: {len([col for col in df.columns if 'typing' in col or 'click' in col or 'decision' in col])}")
    print(f"Network features: {len([col for col in df.columns if 'ip_' in col or 'vpn' in col or 'proxy' in col])}")
    print(f"Synthetic features: {len([col for col in df.columns if 'synthetic' in col or 'ai_generation' in col])}")
    
    print("\n✅ Advanced data generation system ready!")
