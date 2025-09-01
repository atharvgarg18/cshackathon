"""
Feature Engineering for Fraud Detection
Advanced feature extraction and engineering for transaction data
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.feature_selection import SelectKBest, f_classif
import warnings
warnings.filterwarnings('ignore')

class FeatureEngineer:
    def __init__(self):
        """Initialize feature engineering components"""
        self.scalers = {}
        self.encoders = {}
        self.feature_names = []
        self.selected_features = []
        
    def create_time_features(self, df):
        """Create comprehensive time-based features"""
        df = df.copy()
        
        # Convert timestamp to datetime
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Basic time features
        df['hour'] = df['timestamp'].dt.hour
        df['day_of_week'] = df['timestamp'].dt.dayofweek
        df['day_of_month'] = df['timestamp'].dt.day
        df['month'] = df['timestamp'].dt.month
        df['quarter'] = df['timestamp'].dt.quarter
        df['is_weekend'] = (df['timestamp'].dt.dayofweek >= 5).astype(int)
        
        # Business hours (9 AM to 6 PM)
        df['is_business_hours'] = ((df['hour'] >= 9) & (df['hour'] <= 18)).astype(int)
        
        # Late night hours (11 PM to 6 AM)
        df['is_late_night'] = ((df['hour'] >= 23) | (df['hour'] <= 6)).astype(int)
        
        # Cyclical encoding for time features
        df['hour_sin'] = np.sin(2 * np.pi * df['hour'] / 24)
        df['hour_cos'] = np.cos(2 * np.pi * df['hour'] / 24)
        df['day_sin'] = np.sin(2 * np.pi * df['day_of_week'] / 7)
        df['day_cos'] = np.cos(2 * np.pi * df['day_of_week'] / 7)
        df['month_sin'] = np.sin(2 * np.pi * df['month'] / 12)
        df['month_cos'] = np.cos(2 * np.pi * df['month'] / 12)
        
        return df
    
    def create_user_behavior_features(self, df):
        """Create user behavior and historical features"""
        df = df.copy()
        df = df.sort_values(['user_id', 'timestamp']).reset_index(drop=True)
        
        # Transaction frequency features
        df['transactions_last_hour'] = df.groupby('user_id')['timestamp'].transform(
            lambda x: x.rolling('1H', on=x).count() - 1
        )
        df['transactions_last_day'] = df.groupby('user_id')['timestamp'].transform(
            lambda x: x.rolling('1D', on=x).count() - 1
        )
        df['transactions_last_week'] = df.groupby('user_id')['timestamp'].transform(
            lambda x: x.rolling('7D', on=x).count() - 1
        )
        
        # Amount-based features
        df['amount_last_day'] = df.groupby('user_id')['amount'].transform(
            lambda x: x.rolling(window=24, min_periods=1).sum() - x
        )
        df['avg_amount_last_week'] = df.groupby('user_id')['amount'].transform(
            lambda x: x.rolling(window=168, min_periods=1).mean()
        )
        
        # Time between transactions
        df['time_since_last_transaction'] = df.groupby('user_id')['timestamp'].diff().dt.total_seconds().fillna(0)
        df['avg_time_between_transactions'] = df.groupby('user_id')['time_since_last_transaction'].transform(
            lambda x: x.rolling(window=10, min_periods=1).mean()
        )
        
        # User transaction patterns
        df['user_total_transactions'] = df.groupby('user_id').cumcount() + 1
        df['user_unique_merchants'] = df.groupby('user_id')['merchant_category'].transform(
            lambda x: x.expanding().nunique()
        )
        df['user_unique_locations'] = df.groupby('user_id')['location'].transform(
            lambda x: x.expanding().nunique()
        )
        
        # Amount deviation features
        df['user_mean_amount'] = df.groupby('user_id')['amount'].transform(
            lambda x: x.expanding().mean()
        )
        df['user_std_amount'] = df.groupby('user_id')['amount'].transform(
            lambda x: x.expanding().std().fillna(0)
        )
        df['amount_z_score'] = np.where(
            df['user_std_amount'] > 0,
            (df['amount'] - df['user_mean_amount']) / df['user_std_amount'],
            0
        )
        
        # Velocity features
        df['amount_velocity_1h'] = df.groupby('user_id')['amount'].transform(
            lambda x: x.rolling('1H', on=df.loc[x.index, 'timestamp']).sum()
        )
        df['amount_velocity_24h'] = df.groupby('user_id')['amount'].transform(
            lambda x: x.rolling('24H', on=df.loc[x.index, 'timestamp']).sum()
        )
        
        return df
    
    def create_merchant_features(self, df):
        """Create merchant and location-based features"""
        df = df.copy()
        
        # Merchant category encoding
        merchant_freq = df['merchant_category'].value_counts(normalize=True)
        df['merchant_category_frequency'] = df['merchant_category'].map(merchant_freq)
        
        # Location-based features
        location_freq = df['location'].value_counts(normalize=True)
        df['location_frequency'] = df['location'].map(location_freq)
        
        # Risk scores based on historical data
        merchant_fraud_rate = df.groupby('merchant_category')['is_fraud'].mean()
        df['merchant_risk_score'] = df['merchant_category'].map(merchant_fraud_rate).fillna(0)
        
        location_fraud_rate = df.groupby('location')['is_fraud'].mean()
        df['location_risk_score'] = df['location'].map(location_fraud_rate).fillna(0)
        
        # User's familiarity with merchant/location
        df['user_merchant_familiarity'] = df.groupby(['user_id', 'merchant_category']).cumcount()
        df['user_location_familiarity'] = df.groupby(['user_id', 'location']).cumcount()
        
        return df
    
    def create_anomaly_features(self, df):
        """Create anomaly detection features"""
        df = df.copy()
        
        # Amount percentiles within user history
        df['amount_percentile_user'] = df.groupby('user_id')['amount'].transform(
            lambda x: x.expanding().rank(pct=True)
        )
        
        # Time patterns
        user_common_hours = df.groupby('user_id')['hour'].apply(
            lambda x: x.mode().iloc[0] if not x.mode().empty else 12
        )
        df['hour_deviation'] = abs(df['hour'] - df['user_id'].map(user_common_hours))
        
        # Geographic consistency
        user_common_region = df.groupby('user_id')['region'].apply(
            lambda x: x.mode().iloc[0] if not x.mode().empty else 'US_East'
        )
        df['region_consistency'] = (df['region'] == df['user_id'].map(user_common_region)).astype(int)
        
        # Sequence anomalies
        df['consecutive_transactions'] = df.groupby('user_id').apply(
            lambda group: (group['time_since_last_transaction'] < 300).astype(int).groupby(
                (group['time_since_last_transaction'] >= 300).cumsum()
            ).cumsum()
        ).values
        
        return df
    
    def encode_categorical_features(self, df, fit=True):
        """Encode categorical features"""
        df = df.copy()
        categorical_features = ['merchant_category', 'location', 'region']
        
        for feature in categorical_features:
            if feature in df.columns:
                if fit:
                    self.encoders[feature] = LabelEncoder()
                    df[f'{feature}_encoded'] = self.encoders[feature].fit_transform(df[feature].astype(str))
                else:
                    if feature in self.encoders:
                        # Handle unseen categories
                        df[f'{feature}_encoded'] = df[feature].astype(str).map(
                            lambda x: self.encoders[feature].transform([x])[0] 
                            if x in self.encoders[feature].classes_ else -1
                        )
                    else:
                        df[f'{feature}_encoded'] = -1
        
        return df
    
    def scale_features(self, df, fit=True):
        """Scale numerical features"""
        df = df.copy()
        
        # Identify numerical features (exclude target and identifier columns)
        exclude_cols = ['transaction_id', 'user_id', 'timestamp', 'is_fraud', 
                       'merchant_name', 'merchant_category', 'location', 'region']
        numerical_features = [col for col in df.columns if col not in exclude_cols 
                            and df[col].dtype in ['int64', 'float64']]
        
        if fit:
            self.scalers['numerical'] = StandardScaler()
            df[numerical_features] = self.scalers['numerical'].fit_transform(df[numerical_features])
        else:
            if 'numerical' in self.scalers:
                df[numerical_features] = self.scalers['numerical'].transform(df[numerical_features])
        
        return df
    
    def select_features(self, df, target_col='is_fraud', k=50, fit=True):
        """Select top k features using statistical tests"""
        
        # Prepare feature matrix
        feature_cols = [col for col in df.columns if col not in [
            'transaction_id', 'user_id', 'timestamp', 'is_fraud',
            'merchant_name', 'merchant_category', 'location', 'region'
        ]]
        
        X = df[feature_cols].fillna(0)
        y = df[target_col]
        
        if fit:
            # Select features
            selector = SelectKBest(score_func=f_classif, k=min(k, len(feature_cols)))
            X_selected = selector.fit_transform(X, y)
            
            # Store selected feature names
            self.selected_features = [feature_cols[i] for i in selector.get_support(indices=True)]
            self.feature_selector = selector
            
            print(f"Selected {len(self.selected_features)} features out of {len(feature_cols)}")
            
        else:
            if hasattr(self, 'feature_selector') and self.selected_features:
                X_selected = self.feature_selector.transform(X)
            else:
                X_selected = X[self.selected_features] if self.selected_features else X
        
        # Return dataframe with selected features
        selected_df = pd.DataFrame(X_selected, columns=self.selected_features[:X_selected.shape[1]], 
                                 index=df.index)
        
        # Add back essential columns
        for col in ['transaction_id', 'user_id', 'timestamp', 'is_fraud']:
            if col in df.columns:
                selected_df[col] = df[col]
        
        return selected_df
    
    def engineer_features(self, df, fit=True, select_features=True):
        """Complete feature engineering pipeline"""
        print("Starting feature engineering...")
        
        # Create time-based features
        print("Creating time features...")
        df = self.create_time_features(df)
        
        # Create user behavior features
        print("Creating user behavior features...")
        df = self.create_user_behavior_features(df)
        
        # Create merchant features
        print("Creating merchant features...")
        df = self.create_merchant_features(df)
        
        # Create anomaly features
        print("Creating anomaly features...")
        df = self.create_anomaly_features(df)
        
        # Encode categorical features
        print("Encoding categorical features...")
        df = self.encode_categorical_features(df, fit=fit)
        
        # Scale features
        print("Scaling features...")
        df = self.scale_features(df, fit=fit)
        
        # Feature selection
        if select_features and 'is_fraud' in df.columns:
            print("Selecting features...")
            df = self.select_features(df, fit=fit)
        
        print(f"Feature engineering complete. Final shape: {df.shape}")
        return df
    
    def get_feature_importance_report(self, df):
        """Generate a feature importance report"""
        if not hasattr(self, 'feature_selector'):
            return "Feature selector not fitted yet."
        
        feature_cols = [col for col in df.columns if col not in [
            'transaction_id', 'user_id', 'timestamp', 'is_fraud',
            'merchant_name', 'merchant_category', 'location', 'region'
        ]]
        
        scores = self.feature_selector.scores_
        feature_importance = pd.DataFrame({
            'feature': feature_cols,
            'score': scores
        }).sort_values('score', ascending=False)
        
        return feature_importance

if __name__ == "__main__":
    # Test the feature engineering pipeline
    print("Testing feature engineering pipeline...")
    
    # Load sample data
    df = pd.read_csv('../data/transactions.csv')
    
    # Initialize feature engineer
    fe = FeatureEngineer()
    
    # Engineer features
    df_engineered = fe.engineer_features(df, fit=True)
    
    print(f"Original shape: {df.shape}")
    print(f"Engineered shape: {df_engineered.shape}")
    print(f"Selected features: {len(fe.selected_features)}")
    
    # Save engineered data
    df_engineered.to_csv('../data/transactions_engineered.csv', index=False)
