"""
Advanced Feature Engineering System
==================================

This module creates 150+ sophisticated features for fraud detection including:
- Cognitive behavioral features
- Biometric pattern analysis
- Temporal sequence features
- Network analysis features
- Synthetic identity detection features
- Cross-dimensional analysis features
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
from typing import Dict, List, Tuple, Optional
from scipy import stats
from sklearn.preprocessing import StandardScaler, LabelEncoder
import warnings
warnings.filterwarnings('ignore')

class AdvancedFeatureEngineer:
    """
    Advanced feature engineering system that creates 150+ features for
    sophisticated fraud detection including cognitive, biometric, temporal,
    network, and synthetic identity features.
    """
    
    def __init__(self):
        """Initialize the advanced feature engineer."""
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.user_profiles = {}
        self.feature_names = []
        
    def create_cognitive_behavioral_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create cognitive and behavioral analysis features."""
        
        print("🧠 Creating cognitive behavioral features...")
        
        # Decision-making features
        df['decision_speed_category'] = pd.cut(df['decision_latency_seconds'], 
                                              bins=[0, 2, 8, 30, float('inf')], 
                                              labels=['fast', 'normal', 'slow', 'suspicious'])
        
        # Confidence and stress interaction
        df['confidence_stress_ratio'] = df['confidence_level'] / (df['stress_level_indicator'] + 0.001)
        df['cognitive_strain_indicator'] = df['cognitive_load_score'] * df['stress_level_indicator']
        df['attention_confidence_product'] = df['attention_focus_score'] * df['confidence_level']
        
        # Typing behavior analysis
        df['typing_speed_zscore'] = stats.zscore(df['typing_speed_wpm'])
        df['typing_consistency_category'] = pd.cut(df['typing_rhythm_consistency'],
                                                  bins=[0, 0.5, 0.7, 0.9, 1.0],
                                                  labels=['poor', 'fair', 'good', 'excellent'])
        
        # Mouse behavior patterns
        df['mouse_click_efficiency'] = df['click_precision'] / (df['mouse_movement_entropy'] + 0.001)
        df['interaction_smoothness'] = df['click_precision'] * df['typing_rhythm_consistency']
        
        # Composite cognitive scores
        df['cognitive_anomaly_score'] = (
            df['decision_latency_seconds'] / 30.0 * 0.3 +
            (1 - df['confidence_level']) * 0.25 +
            df['stress_level_indicator'] * 0.25 +
            df['cognitive_load_score'] * 0.2
        )
        
        # Behavioral consistency metrics
        df['behavioral_consistency_score'] = (
            df['typing_rhythm_consistency'] * 0.4 +
            df['click_precision'] * 0.3 +
            df['attention_focus_score'] * 0.3
        )
        
        # Decision confidence indicators
        df['decision_confidence_indicator'] = np.where(
            (df['decision_latency_seconds'] < 2) & (df['confidence_level'] > 0.8), 1,
            np.where((df['decision_latency_seconds'] > 30) & (df['confidence_level'] < 0.5), -1, 0)
        )
        
        return df
    
    def create_biometric_simulation_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create simulated biometric pattern features."""
        
        print("🔒 Creating biometric simulation features...")
        
        # Keystroke dynamics features
        df['keystroke_consistency_score'] = df['keystroke_dynamics_score'] * df['typing_rhythm_consistency']
        df['keystroke_anomaly_indicator'] = np.where(df['keystroke_dynamics_score'] < 0.3, 1, 0)
        
        # Typing pattern analysis
        df['typing_speed_deviation'] = abs(df['typing_speed_wpm'] - df['typing_speed_wpm'].median())
        df['typing_speed_percentile'] = df['typing_speed_wpm'].rank(pct=True)
        
        # Mouse movement sophistication
        df['mouse_movement_naturalness'] = 1 - df['mouse_movement_entropy']
        df['mouse_precision_score'] = df['click_precision'] * df['mouse_movement_naturalness']
        
        # Interaction pattern features
        df['user_interface_proficiency'] = (
            df['click_precision'] * 0.4 +
            df['mouse_movement_naturalness'] * 0.3 +
            (df['typing_speed_wpm'] / 300) * 0.3
        )
        
        # Biometric consistency indicators
        df['biometric_consistency_flag'] = np.where(
            (df['keystroke_dynamics_score'] > 0.7) & 
            (df['typing_rhythm_consistency'] > 0.7) &
            (df['click_precision'] > 0.7), 1, 0
        )
        
        # Pressure and timing analysis
        df['interaction_timing_score'] = df['keystroke_dynamics_score'] * df['click_precision']
        df['behavioral_biometric_score'] = (
            df['keystroke_dynamics_score'] * 0.3 +
            df['typing_rhythm_consistency'] * 0.3 +
            df['click_precision'] * 0.2 +
            df['mouse_movement_naturalness'] * 0.2
        )
        
        return df
    
    def create_temporal_sequence_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create temporal and sequence analysis features."""
        
        print("⏰ Creating temporal sequence features...")
        
        # Convert timestamp to datetime
        df['datetime'] = pd.to_datetime(df['timestamp'])
        
        # Time-based features
        df['hour_sin'] = np.sin(2 * np.pi * df['hour'] / 24)
        df['hour_cos'] = np.cos(2 * np.pi * df['hour'] / 24)
        df['day_sin'] = np.sin(2 * np.pi * df['day_of_week'] / 7)
        df['day_cos'] = np.cos(2 * np.pi * df['day_of_week'] / 7)
        
        # Transaction timing patterns
        df['is_business_hours'] = ((df['hour'] >= 9) & (df['hour'] <= 17) & (df['day_of_week'] < 5)).astype(int)
        df['is_peak_hours'] = df['hour'].isin([12, 13, 17, 18, 19]).astype(int)
        df['is_unusual_hour'] = ((df['hour'] < 6) | (df['hour'] > 23)).astype(int)
        
        # Sequence analysis from pre-transaction events
        def extract_sequence_features(events_json):
            try:
                events = json.loads(events_json)
                if not events:
                    return 0, 0, 0, 0
                
                risk_scores = [event['event_risk_score'] for event in events]
                time_gaps = [event['time_to_transaction_seconds'] for event in events]
                
                avg_risk = np.mean(risk_scores)
                max_risk = max(risk_scores)
                risk_trend = np.polyfit(range(len(risk_scores)), risk_scores, 1)[0]  # Slope
                avg_time_gap = np.mean(time_gaps)
                
                return avg_risk, max_risk, risk_trend, avg_time_gap
            except:
                return 0, 0, 0, 0
        
        sequence_features = df['pre_transaction_events'].apply(extract_sequence_features)
        df['pre_transaction_avg_risk'] = [x[0] for x in sequence_features]
        df['pre_transaction_max_risk'] = [x[1] for x in sequence_features]
        df['pre_transaction_risk_trend'] = [x[2] for x in sequence_features]
        df['pre_transaction_avg_time_gap'] = [x[3] for x in sequence_features]
        
        # Temporal anomaly detection
        df['time_since_midnight'] = df['hour'] * 60 + pd.to_datetime(df['timestamp']).dt.minute
        df['time_anomaly_score'] = abs(df['time_since_midnight'] - 720) / 720  # Distance from noon
        
        # Weekly pattern analysis
        df['is_monday'] = (df['day_of_week'] == 0).astype(int)
        df['is_friday'] = (df['day_of_week'] == 4).astype(int)
        df['weekend_proximity'] = np.minimum(df['day_of_week'], 6 - df['day_of_week'])
        
        return df
    
    def create_network_analysis_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create network and connection analysis features."""
        
        print("🌐 Creating network analysis features...")
        
        # IP reputation and risk features
        df['ip_risk_category'] = pd.cut(df['ip_reputation_score'],
                                       bins=[0, 0.3, 0.6, 0.8, 1.0],
                                       labels=['high_risk', 'medium_risk', 'low_risk', 'trusted'])
        
        # VPN and proxy analysis
        df['vpn_risk_level'] = pd.cut(df['vpn_probability'],
                                     bins=[0, 0.2, 0.5, 0.8, 1.0],
                                     labels=['low', 'medium', 'high', 'very_high'])
        
        df['proxy_risk_score'] = df['proxy_indicators'] / 8.0  # Normalize to 0-1
        df['anonymization_score'] = (df['vpn_probability'] * 0.6 + df['proxy_risk_score'] * 0.4)
        
        # Geolocation consistency features
        df['location_trust_score'] = df['geolocation_consistency'] * df['ip_reputation_score']
        df['location_anomaly_flag'] = (df['geolocation_consistency'] < 0.5).astype(int)
        
        # Connection pattern analysis
        df['connection_speed_category'] = pd.cut(df['connection_speed_mbps'],
                                                bins=[0, 50, 200, 500, float('inf')],
                                                labels=['slow', 'medium', 'fast', 'very_fast'])
        
        # ISP and network provider analysis
        df['isp_risk_score'] = df['isp_provider'].map({
            'Comcast': 0.1, 'Verizon': 0.1, 'AT&T': 0.1, 'Unknown': 0.8
        }).fillna(0.5)
        
        # Network consistency scoring
        df['network_consistency_score'] = (
            df['ip_reputation_score'] * 0.3 +
            df['geolocation_consistency'] * 0.3 +
            (1 - df['vpn_probability']) * 0.2 +
            (1 - df['proxy_risk_score']) * 0.2
        )
        
        # Anonymization detection
        df['high_anonymization_flag'] = (
            (df['vpn_probability'] > 0.7) | 
            (df['proxy_indicators'] > 5) |
            (df['ip_reputation_score'] < 0.3)
        ).astype(int)
        
        return df
    
    def create_synthetic_identity_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create synthetic identity detection features."""
        
        print("🎭 Creating synthetic identity detection features...")
        
        # Profile completeness analysis
        df['profile_quality_score'] = (
            df['profile_completeness_score'] * 0.4 +
            df['data_consistency_score'] * 0.3 +
            df['behavioral_naturalness_score'] * 0.3
        )
        
        # AI generation indicators
        df['ai_generation_risk'] = pd.cut(df['ai_generation_probability'],
                                         bins=[0, 0.2, 0.5, 0.8, 1.0],
                                         labels=['low', 'medium', 'high', 'very_high'])
        
        # Synthetic behavior patterns
        df['synthetic_behavior_score'] = (
            (1 - df['behavioral_naturalness_score']) * 0.4 +
            df['creation_pattern_anomaly'] * 0.3 +
            df['ai_generation_probability'] * 0.3
        )
        
        # Identity verification confidence
        df['identity_confidence_category'] = pd.cut(df['identity_verification_confidence'],
                                                   bins=[0, 0.3, 0.6, 0.8, 1.0],
                                                   labels=['very_low', 'low', 'medium', 'high'])
        
        # Social media presence analysis
        df['social_presence_anomaly'] = (df['social_media_presence_score'] < 0.3).astype(int)
        df['digital_footprint_score'] = (
            df['social_media_presence_score'] * 0.5 +
            df['identity_verification_confidence'] * 0.5
        )
        
        # Composite synthetic detection score
        df['synthetic_identity_flag'] = (
            (df['synthetic_behavior_score'] > 0.7) |
            (df['ai_generation_probability'] > 0.8) |
            (df['profile_quality_score'] < 0.4)
        ).astype(int)
        
        return df
    
    def create_device_fingerprint_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create device fingerprinting features."""
        
        print("📱 Creating device fingerprint features...")
        
        # Screen resolution analysis
        df['screen_resolution_category'] = df['screen_resolution'].map({
            '1920x1080': 'standard_hd',
            '1366x768': 'laptop_standard',
            '1440x900': 'laptop_wide',
            '1536x864': 'scaled'
        }).fillna('other')
        
        # Browser and environment consistency
        df['environment_consistency_score'] = (
            df['cookies_enabled'].astype(int) * 0.3 +
            df['javascript_enabled'].astype(int) * 0.3 +
            (df['plugins_enabled'] / 25.0) * 0.4
        )
        
        # Fingerprint uniqueness analysis
        df['canvas_fingerprint_entropy'] = df['canvas_fingerprint'].astype(str).apply(len)
        df['webgl_fingerprint_entropy'] = df['webgl_fingerprint'].astype(str).apply(len)
        df['audio_fingerprint_entropy'] = df['audio_fingerprint'].astype(str).apply(len)
        
        df['fingerprint_complexity_score'] = (
            df['canvas_fingerprint_entropy'] / 6.0 * 0.33 +
            df['webgl_fingerprint_entropy'] / 6.0 * 0.33 +
            df['audio_fingerprint_entropy'] / 6.0 * 0.34
        )
        
        # Device consistency indicators
        df['device_consistency_flag'] = (
            df['environment_consistency_score'] > 0.7
        ).astype(int)
        
        # Timezone consistency
        df['timezone_consistency_flag'] = df['time_zone_consistency'].astype(int)
        
        return df
    
    def create_amount_and_merchant_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create transaction amount and merchant analysis features."""
        
        print("💰 Creating amount and merchant features...")
        
        # Amount analysis
        df['amount_log'] = np.log1p(df['amount'])
        df['amount_zscore'] = stats.zscore(df['amount'])
        df['amount_percentile'] = df['amount'].rank(pct=True)
        
        # Amount categories
        df['amount_category'] = pd.cut(df['amount'],
                                      bins=[0, 10, 50, 200, 1000, float('inf')],
                                      labels=['micro', 'small', 'medium', 'large', 'very_large'])
        
        # Round number detection
        df['is_round_amount'] = (df['amount'] % 10 == 0).astype(int)
        df['is_very_round_amount'] = (df['amount'] % 100 == 0).astype(int)
        
        # Merchant category risk scoring
        merchant_risk_map = {
            'grocery': 0.1, 'gas_station': 0.15, 'restaurant': 0.2,
            'online_retail': 0.25, 'electronics': 0.4, 'luxury_goods': 0.6,
            'gambling': 0.8, 'cryptocurrency': 0.9
        }
        df['merchant_category_risk'] = df['merchant_category'].map(merchant_risk_map).fillna(0.5)
        
        # Payment method analysis
        df['payment_method_risk'] = df['payment_method'].map({
            'credit_card': 0.3, 'debit_card': 0.2, 'bank_transfer': 0.1
        }).fillna(0.4)
        
        # Channel risk analysis
        df['channel_risk'] = df['channel'].map({
            'online': 0.4, 'mobile': 0.3, 'atm': 0.2, 'pos': 0.1
        }).fillna(0.35)
        
        # Amount-merchant consistency
        df['amount_merchant_consistency'] = np.where(
            ((df['merchant_category'] == 'grocery') & (df['amount'] > 500)) |
            ((df['merchant_category'] == 'gas_station') & (df['amount'] > 200)) |
            ((df['merchant_category'] == 'restaurant') & (df['amount'] > 300)),
            0, 1
        )
        
        return df
    
    def create_user_behavioral_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create user-specific behavioral pattern features."""
        
        print("👤 Creating user behavioral features...")
        
        # User-level aggregations
        user_stats = df.groupby('user_id').agg({
            'amount': ['mean', 'std', 'min', 'max', 'count'],
            'merchant_category': lambda x: x.nunique(),
            'hour': lambda x: x.nunique(),
            'is_weekend': 'mean',
            'cognitive_risk_score': 'mean',
            'network_risk_score': 'mean'
        }).round(3)
        
        # Flatten column names
        user_stats.columns = ['_'.join(col).strip() for col in user_stats.columns]
        user_stats = user_stats.add_prefix('user_')
        
        # Merge back to original dataframe
        df = df.merge(user_stats, left_on='user_id', right_index=True, how='left')
        
        # User transaction patterns
        df['amount_vs_user_avg'] = df['amount'] / (df['user_amount_mean'] + 0.001)
        df['amount_vs_user_std'] = abs(df['amount'] - df['user_amount_mean']) / (df['user_amount_std'] + 0.001)
        
        # User consistency scores
        df['user_merchant_diversity'] = df['user_merchant_category_<lambda>']
        df['user_time_diversity'] = df['user_hour_<lambda>']
        df['user_weekend_preference'] = df['user_is_weekend_mean']
        
        # Behavioral deviation indicators
        df['behavioral_deviation_score'] = (
            np.minimum(df['amount_vs_user_avg'], 5) * 0.4 +  # Cap at 5x to avoid outliers
            np.minimum(df['amount_vs_user_std'], 3) * 0.3 +   # Cap at 3 std devs
            abs(df['cognitive_risk_score'] - df['user_cognitive_risk_score_mean']) * 0.3
        )
        
        return df
    
    def create_cross_dimensional_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create cross-dimensional analysis features that combine multiple aspects."""
        
        print("🔗 Creating cross-dimensional features...")
        
        # Cognitive-Network interaction
        df['cognitive_network_risk'] = df['cognitive_risk_score'] * df['network_risk_score']
        df['trust_confidence_interaction'] = df['confidence_level'] * df['network_consistency_score']
        
        # Behavioral-Temporal interaction
        df['behavioral_time_anomaly'] = df['behavioral_consistency_score'] * df['time_anomaly_score']
        df['decision_timing_risk'] = np.where(
            (df['is_unusual_hour'] == 1) & (df['decision_latency_seconds'] < 2), 1, 0
        )
        
        # Amount-Behavior interaction
        df['amount_confidence_interaction'] = df['amount_zscore'] * (1 - df['confidence_level'])
        df['large_amount_quick_decision'] = np.where(
            (df['amount'] > df['amount'].quantile(0.9)) & 
            (df['decision_latency_seconds'] < 2), 1, 0
        )
        
        # Synthetic-Behavioral interaction
        df['synthetic_behavioral_risk'] = df['synthetic_risk_score'] * df['cognitive_risk_score']
        df['ai_behavior_consistency'] = abs(df['ai_generation_probability'] - df['behavioral_naturalness_score'])
        
        # Multi-dimensional risk scoring
        df['comprehensive_risk_score'] = (
            df['cognitive_risk_score'] * 0.25 +
            df['network_risk_score'] * 0.25 +
            df['synthetic_risk_score'] * 0.20 +
            df['merchant_category_risk'] * 0.15 +
            df['behavioral_deviation_score'] * 0.15
        )
        
        # Anomaly combination indicators
        df['multiple_anomaly_flag'] = (
            (df['cognitive_risk_score'] > 0.7).astype(int) +
            (df['network_risk_score'] > 0.7).astype(int) +
            (df['synthetic_risk_score'] > 0.7).astype(int) +
            (df['amount_vs_user_avg'] > 3).astype(int)
        )
        
        # Trust vs Risk contradiction
        df['trust_risk_contradiction'] = abs(
            df['confidence_level'] - (1 - df['comprehensive_risk_score'])
        )
        
        return df
    
    def create_advanced_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create comprehensive feature set with 150+ features for advanced fraud detection.
        """
        
        print("🚀 Starting advanced feature engineering...")
        print(f"Input data shape: {df.shape}")
        
        # Create different feature categories
        df = self.create_cognitive_behavioral_features(df)
        df = self.create_biometric_simulation_features(df)
        df = self.create_temporal_sequence_features(df)
        df = self.create_network_analysis_features(df)
        df = self.create_synthetic_identity_features(df)
        df = self.create_device_fingerprint_features(df)
        df = self.create_amount_and_merchant_features(df)
        df = self.create_user_behavioral_features(df)
        df = self.create_cross_dimensional_features(df)
        
        # Encode categorical variables
        categorical_columns = df.select_dtypes(include=['object', 'category']).columns
        categorical_columns = [col for col in categorical_columns if col not in [
            'transaction_id', 'user_id', 'timestamp', 'merchant_name', 'merchant_id', 
            'device_id', 'user_agent', 'pre_transaction_events'
        ]]
        
        print(f"🏷️ Encoding {len(categorical_columns)} categorical features...")
        for col in categorical_columns:
            if col not in self.label_encoders:
                self.label_encoders[col] = LabelEncoder()
            
            # Handle unseen values
            unique_values = df[col].unique()
            self.label_encoders[col].fit(unique_values)
            df[col + '_encoded'] = self.label_encoders[col].transform(df[col])
        
        # Create feature importance indicators
        feature_importance_cols = [
            'comprehensive_risk_score', 'cognitive_risk_score', 'network_risk_score',
            'synthetic_risk_score', 'behavioral_deviation_score', 'amount_vs_user_avg'
        ]
        
        df['high_risk_feature_count'] = sum(
            (df[col] > 0.7).astype(int) for col in feature_importance_cols
        )
        
        # Final feature count
        feature_columns = [col for col in df.columns if col not in [
            'transaction_id', 'user_id', 'timestamp', 'merchant_name', 'merchant_id',
            'device_id', 'user_agent', 'pre_transaction_events', 'datetime', 'is_fraud'
        ]]
        
        print(f"✅ Feature engineering complete!")
        print(f"Output data shape: {df.shape}")
        print(f"Total features created: {len(feature_columns)}")
        print(f"Cognitive features: {len([col for col in feature_columns if 'cognitive' in col or 'decision' in col or 'confidence' in col])}")
        print(f"Network features: {len([col for col in feature_columns if 'network' in col or 'ip_' in col or 'vpn' in col])}")
        print(f"Temporal features: {len([col for col in feature_columns if 'hour' in col or 'day' in col or 'time' in col])}")
        print(f"Behavioral features: {len([col for col in feature_columns if 'behavioral' in col or 'typing' in col or 'mouse' in col])}")
        print(f"Synthetic features: {len([col for col in feature_columns if 'synthetic' in col or 'ai_generation' in col])}")
        
        self.feature_names = feature_columns
        return df

# Example usage and testing
if __name__ == "__main__":
    print("🚀 Testing Advanced Feature Engineering System...")
    
    # This would normally use data from the advanced data generator
    # For testing, we'll create a small sample
    sample_data = pd.DataFrame({
        'transaction_id': ['txn_001', 'txn_002'],
        'user_id': ['user_001', 'user_002'], 
        'timestamp': ['2025-08-31 10:30:00', '2025-08-31 14:15:00'],
        'amount': [150.50, 2500.00],
        'merchant_category': ['grocery', 'electronics'],
        'is_fraud': [0, 1],
        'decision_latency_seconds': [3.5, 45.2],
        'confidence_level': [0.85, 0.35],
        'stress_level_indicator': [0.2, 0.8],
        'cognitive_load_score': [0.3, 0.7],
        'attention_focus_score': [0.9, 0.4],
        'typing_speed_wpm': [220, 180],
        'typing_rhythm_consistency': [0.85, 0.45],
        'keystroke_dynamics_score': [0.8, 0.3],
        'click_precision': [0.9, 0.5],
        'mouse_movement_entropy': [0.7, 0.3],
        'ip_reputation_score': [0.9, 0.2],
        'vpn_probability': [0.1, 0.8],
        'proxy_indicators': [1, 6],
        'geolocation_consistency': [0.95, 0.3],
        'profile_completeness_score': [0.9, 0.4],
        'behavioral_naturalness_score': [0.85, 0.3],
        'ai_generation_probability': [0.1, 0.9],
        'pre_transaction_events': ['[]', '[]'],
        'hour': [10, 14],
        'day_of_week': [2, 2],
        'is_weekend': [0, 0]
    })
    
    # Add required columns with default values
    required_cols = [
        'data_consistency_score', 'creation_pattern_anomaly', 'social_media_presence_score',
        'identity_verification_confidence', 'screen_resolution', 'cookies_enabled',
        'javascript_enabled', 'plugins_enabled', 'canvas_fingerprint', 'webgl_fingerprint',
        'audio_fingerprint', 'time_zone_consistency', 'merchant_name', 'merchant_id',
        'payment_method', 'channel', 'device_id', 'user_agent', 'connection_speed_mbps',
        'isp_provider'
    ]
    
    for col in required_cols:
        if col not in sample_data.columns:
            if col in ['cookies_enabled', 'javascript_enabled', 'time_zone_consistency']:
                sample_data[col] = True
            elif col in ['plugins_enabled', 'connection_speed_mbps']:
                sample_data[col] = 100
            elif col in ['canvas_fingerprint', 'webgl_fingerprint', 'audio_fingerprint']:
                sample_data[col] = '123456'
            else:
                sample_data[col] = 'test_value'
    
    # Initialize feature engineer
    feature_engineer = AdvancedFeatureEngineer()
    
    # Create features
    enhanced_df = feature_engineer.create_advanced_features(sample_data)
    
    print(f"\n📊 Sample Enhanced Data Shape: {enhanced_df.shape}")
    print(f"✅ Advanced feature engineering system ready!")
