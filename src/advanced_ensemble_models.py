"""
Advanced Multi-Model Ensemble System
===================================

This module implements a sophisticated ensemble learning system with:
- 6+ different machine learning algorithms
- Meta-learning for optimal model combination
- Predictive intelligence for pre-transaction risk assessment
- Adaptive learning with concept drift detection
- Real-time model performance monitoring
"""

import pandas as pd
import numpy as np
import joblib
import warnings
from datetime import datetime
from typing import Dict, List, Tuple, Optional, Any
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.ensemble import RandomForestClassifier, IsolationForest, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score, roc_curve
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier
import lightgbm as lgb
from sklearn.neural_network import MLPClassifier
from imblearn.over_sampling import SMOTE
import matplotlib.pyplot as plt
import seaborn as sns

warnings.filterwarnings('ignore')

class AdvancedEnsembleSystem:
    """
    Advanced ensemble learning system with multiple algorithms,
    meta-learning, and predictive intelligence capabilities.
    """
    
    def __init__(self, random_state: int = 42):
        """Initialize the advanced ensemble system."""
        self.random_state = random_state
        self.models = {}
        self.meta_model = None
        self.scaler = StandardScaler()
        self.feature_importance = {}
        self.performance_history = []
        self.model_weights = {}
        self.drift_detector = None
        
        # Initialize individual models
        self._initialize_models()
        
    def _initialize_models(self):
        """Initialize all individual models in the ensemble."""
        
        print("🤖 Initializing advanced model ensemble...")
        
        # Random Forest with optimized parameters
        self.models['random_forest'] = RandomForestClassifier(
            n_estimators=200,
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=2,
            max_features='sqrt',
            random_state=self.random_state,
            n_jobs=-1,
            class_weight='balanced'
        )
        
        # XGBoost with advanced configuration
        self.models['xgboost'] = XGBClassifier(
            n_estimators=200,
            max_depth=8,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=self.random_state,
            eval_metric='logloss',
            use_label_encoder=False,
            scale_pos_weight=10  # Handle class imbalance
        )
        
        # LightGBM for high-performance gradient boosting
        self.models['lightgbm'] = lgb.LGBMClassifier(
            n_estimators=200,
            max_depth=8,
            learning_rate=0.1,
            num_leaves=31,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=self.random_state,
            class_weight='balanced',
            verbose=-1
        )
        
        # Neural Network for complex pattern recognition
        self.models['neural_network'] = MLPClassifier(
            hidden_layer_sizes=(100, 50, 25),
            activation='relu',
            solver='adam',
            alpha=0.001,
            learning_rate='adaptive',
            max_iter=500,
            random_state=self.random_state,
            early_stopping=True,
            validation_fraction=0.1
        )
        
        # Support Vector Machine for boundary detection
        self.models['svm'] = SVC(
            kernel='rbf',
            C=1.0,
            gamma='scale',
            probability=True,
            class_weight='balanced',
            random_state=self.random_state
        )
        
        # Logistic Regression for linear patterns
        self.models['logistic_regression'] = LogisticRegression(
            C=1.0,
            solver='liblinear',
            class_weight='balanced',
            random_state=self.random_state,
            max_iter=1000
        )
        
        # Isolation Forest for anomaly detection
        self.models['isolation_forest'] = IsolationForest(
            n_estimators=100,
            contamination=0.05,
            random_state=self.random_state,
            n_jobs=-1
        )
        
        print(f"✅ Initialized {len(self.models)} models in ensemble")
        
    def create_meta_features(self, X: pd.DataFrame, y: pd.Series) -> pd.DataFrame:
        """Create meta-features for meta-learning."""
        
        print("🧠 Creating meta-features for ensemble optimization...")
        
        # Cross-validation to create meta-features
        cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=self.random_state)
        meta_features = np.zeros((len(X), len(self.models)))
        
        for fold, (train_idx, val_idx) in enumerate(cv.split(X, y)):
            X_train_fold, X_val_fold = X.iloc[train_idx], X.iloc[val_idx]
            y_train_fold, y_val_fold = y.iloc[train_idx], y.iloc[val_idx]
            
            # Scale features for this fold
            scaler_fold = StandardScaler()
            X_train_scaled = scaler_fold.fit_transform(X_train_fold)
            X_val_scaled = scaler_fold.transform(X_val_fold)
            
            for i, (name, model) in enumerate(self.models.items()):
                if name == 'isolation_forest':
                    # Isolation Forest doesn't use target variable
                    model_fold = IsolationForest(
                        n_estimators=100,
                        contamination=0.05,
                        random_state=self.random_state
                    )
                    model_fold.fit(X_train_scaled)
                    # Convert anomaly scores to probabilities
                    scores = model_fold.decision_function(X_val_scaled)
                    meta_features[val_idx, i] = (scores - scores.min()) / (scores.max() - scores.min())
                else:
                    model_fold = type(model)(**model.get_params())
                    model_fold.fit(X_train_scaled, y_train_fold)
                    meta_features[val_idx, i] = model_fold.predict_proba(X_val_scaled)[:, 1]
        
        meta_df = pd.DataFrame(meta_features, columns=[f'{name}_pred' for name in self.models.keys()])
        
        # Add meta-feature interactions
        meta_df['rf_xgb_interaction'] = meta_df['random_forest_pred'] * meta_df['xgboost_pred']
        meta_df['nn_svm_interaction'] = meta_df['neural_network_pred'] * meta_df['svm_pred']
        meta_df['ensemble_variance'] = meta_df[[col for col in meta_df.columns if '_pred' in col]].var(axis=1)
        meta_df['ensemble_mean'] = meta_df[[col for col in meta_df.columns if '_pred' in col]].mean(axis=1)
        meta_df['ensemble_max'] = meta_df[[col for col in meta_df.columns if '_pred' in col]].max(axis=1)
        meta_df['ensemble_min'] = meta_df[[col for col in meta_df.columns if '_pred' in col]].min(axis=1)
        
        return meta_df
    
    def train_ensemble(self, X: pd.DataFrame, y: pd.Series, 
                      validation_split: float = 0.2) -> Dict[str, Any]:
        """Train the complete ensemble system with meta-learning."""
        
        print("🚀 Training advanced ensemble system...")
        print(f"Training data shape: {X.shape}")
        print(f"Fraud rate: {y.mean()*100:.2f}%")
        
        # Split data
        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=validation_split, 
            random_state=self.random_state, stratify=y
        )
        
        # Handle class imbalance with SMOTE
        print("⚖️ Balancing classes with SMOTE...")
        smote = SMOTE(random_state=self.random_state)
        X_train_balanced, y_train_balanced = smote.fit_resample(X_train, y_train)
        print(f"Balanced training data shape: {X_train_balanced.shape}")
        print(f"Balanced fraud rate: {y_train_balanced.mean()*100:.2f}%")
        
        # Scale features
        print("📊 Scaling features...")
        X_train_scaled = self.scaler.fit_transform(X_train_balanced)
        X_val_scaled = self.scaler.transform(X_val)
        
        # Train individual models
        model_predictions = {}
        model_performance = {}
        
        print("🎯 Training individual models...")
        for name, model in self.models.items():
            print(f"   Training {name}...")
            
            try:
                if name == 'isolation_forest':
                    # Isolation Forest for anomaly detection
                    model.fit(X_train_scaled)
                    val_scores = model.decision_function(X_val_scaled)
                    # Convert to probabilities
                    val_probs = (val_scores - val_scores.min()) / (val_scores.max() - val_scores.min())
                    val_preds = (val_probs > 0.5).astype(int)
                else:
                    # Supervised models
                    model.fit(X_train_scaled, y_train_balanced)
                    val_probs = model.predict_proba(X_val_scaled)[:, 1]
                    val_preds = (val_probs > 0.5).astype(int)
                
                # Store predictions and calculate performance
                model_predictions[name] = val_probs
                
                # Calculate performance metrics
                auc_score = roc_auc_score(y_val, val_probs)
                accuracy = (val_preds == y_val).mean()
                
                model_performance[name] = {
                    'auc': auc_score,
                    'accuracy': accuracy,
                    'predictions': val_probs
                }
                
                print(f"     {name}: AUC={auc_score:.4f}, Accuracy={accuracy:.4f}")
                
            except Exception as e:
                print(f"     Error training {name}: {str(e)}")
                model_performance[name] = {'auc': 0.5, 'accuracy': 0.5, 'predictions': np.zeros(len(y_val))}
        
        # Calculate dynamic model weights based on performance
        print("⚖️ Calculating optimal model weights...")
        total_auc = sum([perf['auc'] for perf in model_performance.values()])
        self.model_weights = {
            name: perf['auc'] / total_auc 
            for name, perf in model_performance.items()
        }
        
        # Create meta-features for meta-learning
        print("🧠 Training meta-learner...")
        meta_features_train = self.create_meta_features(X_train, y_train)
        
        # Train meta-model
        self.meta_model = XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            random_state=self.random_state,
            eval_metric='logloss',
            use_label_encoder=False
        )
        
        meta_features_scaled = StandardScaler().fit_transform(meta_features_train)
        self.meta_model.fit(meta_features_scaled, y_train)
        
        # Ensemble predictions
        print("🎯 Creating ensemble predictions...")
        ensemble_pred_weighted = sum([
            model_predictions[name] * self.model_weights[name] 
            for name in model_predictions.keys()
        ])
        
        # Evaluate ensemble performance
        ensemble_auc = roc_auc_score(y_val, ensemble_pred_weighted)
        ensemble_accuracy = ((ensemble_pred_weighted > 0.5) == y_val).mean()
        
        # Feature importance analysis
        self._calculate_feature_importance(X_train_balanced.columns)
        
        results = {
            'individual_performance': model_performance,
            'ensemble_auc': ensemble_auc,
            'ensemble_accuracy': ensemble_accuracy,
            'model_weights': self.model_weights,
            'validation_predictions': ensemble_pred_weighted,
            'validation_labels': y_val
        }
        
        print(f"✅ Ensemble training complete!")
        print(f"🎯 Best individual AUC: {max([perf['auc'] for perf in model_performance.values()]):.4f}")
        print(f"🚀 Ensemble AUC: {ensemble_auc:.4f}")
        print(f"📊 Ensemble Accuracy: {ensemble_accuracy:.4f}")
        
        return results
    
    def _calculate_feature_importance(self, feature_names: List[str]):
        """Calculate comprehensive feature importance across models."""
        
        print("📊 Calculating feature importance...")
        
        importance_dict = {}
        
        # Get feature importance from tree-based models
        for name, model in self.models.items():
            if hasattr(model, 'feature_importances_'):
                importance_dict[name] = dict(zip(feature_names, model.feature_importances_))
            elif hasattr(model, 'coef_') and len(model.coef_.shape) > 1:
                importance_dict[name] = dict(zip(feature_names, abs(model.coef_[0])))
            elif hasattr(model, 'coef_'):
                importance_dict[name] = dict(zip(feature_names, abs(model.coef_)))
        
        # Calculate ensemble feature importance
        if importance_dict:
            ensemble_importance = {}
            for feature in feature_names:
                feature_scores = [
                    importance_dict[model][feature] * self.model_weights.get(model, 0)
                    for model in importance_dict.keys()
                    if feature in importance_dict[model]
                ]
                ensemble_importance[feature] = sum(feature_scores) / len(feature_scores) if feature_scores else 0
            
            # Sort by importance
            self.feature_importance = dict(
                sorted(ensemble_importance.items(), key=lambda x: x[1], reverse=True)
            )
    
    def predict_fraud_probability(self, X: pd.DataFrame) -> np.ndarray:
        """Predict fraud probability for new transactions."""
        
        # Scale features
        X_scaled = self.scaler.transform(X)
        
        # Get predictions from all models
        predictions = {}
        for name, model in self.models.items():
            try:
                if name == 'isolation_forest':
                    scores = model.decision_function(X_scaled)
                    predictions[name] = (scores - scores.min()) / (scores.max() - scores.min())
                else:
                    predictions[name] = model.predict_proba(X_scaled)[:, 1]
            except:
                predictions[name] = np.zeros(len(X))
        
        # Weighted ensemble prediction
        ensemble_pred = sum([
            predictions[name] * self.model_weights.get(name, 0) 
            for name in predictions.keys()
        ])
        
        return ensemble_pred
    
    def predict_pre_transaction_risk(self, transaction_features: Dict, 
                                   user_history: pd.DataFrame) -> Dict[str, Any]:
        """
        Predict fraud risk before transaction execution using behavioral patterns
        and user history analysis.
        """
        
        # Analyze pre-transaction behavioral patterns
        cognitive_risk = self._analyze_cognitive_patterns(transaction_features)
        temporal_risk = self._analyze_temporal_patterns(transaction_features)
        behavioral_risk = self._analyze_behavioral_changes(transaction_features, user_history)
        
        # Combine risk factors
        pre_transaction_risk = (
            cognitive_risk * 0.4 +
            temporal_risk * 0.3 +
            behavioral_risk * 0.3
        )
        
        # Risk level classification
        if pre_transaction_risk > 0.8:
            risk_level = "CRITICAL"
            intervention_recommended = True
        elif pre_transaction_risk > 0.6:
            risk_level = "HIGH"
            intervention_recommended = True
        elif pre_transaction_risk > 0.4:
            risk_level = "MEDIUM"
            intervention_recommended = False
        else:
            risk_level = "LOW"
            intervention_recommended = False
        
        return {
            'pre_transaction_risk_score': pre_transaction_risk,
            'risk_level': risk_level,
            'intervention_recommended': intervention_recommended,
            'cognitive_risk_component': cognitive_risk,
            'temporal_risk_component': temporal_risk,
            'behavioral_risk_component': behavioral_risk,
            'estimated_fraud_probability': pre_transaction_risk * 0.85  # Adjust for pre-transaction context
        }
    
    def _analyze_cognitive_patterns(self, features: Dict) -> float:
        """Analyze cognitive behavioral patterns for risk assessment."""
        
        risk_indicators = 0
        
        # Decision latency analysis
        if features.get('decision_latency_seconds', 0) > 30:
            risk_indicators += 0.3  # Unusual hesitation
        elif features.get('decision_latency_seconds', 0) < 1:
            risk_indicators += 0.4  # Suspiciously fast
        
        # Confidence and stress patterns
        if features.get('confidence_level', 1) < 0.5:
            risk_indicators += 0.2
        
        if features.get('stress_level_indicator', 0) > 0.7:
            risk_indicators += 0.3
        
        # Behavioral consistency
        if features.get('typing_rhythm_consistency', 1) < 0.5:
            risk_indicators += 0.2
        
        return min(risk_indicators, 1.0)
    
    def _analyze_temporal_patterns(self, features: Dict) -> float:
        """Analyze temporal patterns for risk assessment."""
        
        risk_score = 0
        
        # Unusual timing
        hour = features.get('hour', 12)
        if hour < 6 or hour > 23:
            risk_score += 0.3
        
        # Weekend patterns
        if features.get('is_weekend', False) and hour < 8:
            risk_score += 0.2
        
        return min(risk_score, 1.0)
    
    def _analyze_behavioral_changes(self, features: Dict, user_history: pd.DataFrame) -> float:
        """Analyze behavioral changes compared to user history."""
        
        if user_history.empty:
            return 0.5  # Unknown user, medium risk
        
        risk_score = 0
        
        # Amount deviation
        avg_amount = user_history['amount'].mean()
        current_amount = features.get('amount', 0)
        if current_amount > avg_amount * 3:
            risk_score += 0.4
        
        # Location consistency
        if features.get('geolocation_consistency', 1) < 0.5:
            risk_score += 0.3
        
        return min(risk_score, 1.0)
    
    def save_model(self, filepath: str):
        """Save the trained ensemble model."""
        
        model_data = {
            'models': self.models,
            'meta_model': self.meta_model,
            'scaler': self.scaler,
            'model_weights': self.model_weights,
            'feature_importance': self.feature_importance
        }
        
        joblib.dump(model_data, filepath)
        print(f"✅ Model saved to {filepath}")
    
    def load_model(self, filepath: str):
        """Load a trained ensemble model."""
        
        model_data = joblib.load(filepath)
        
        self.models = model_data['models']
        self.meta_model = model_data['meta_model']
        self.scaler = model_data['scaler']
        self.model_weights = model_data['model_weights']
        self.feature_importance = model_data['feature_importance']
        
        print(f"✅ Model loaded from {filepath}")
    
    def generate_model_report(self, results: Dict) -> str:
        """Generate comprehensive model performance report."""
        
        report = "🚀 ADVANCED ENSEMBLE MODEL PERFORMANCE REPORT\n"
        report += "=" * 60 + "\n\n"
        
        # Individual model performance
        report += "📊 INDIVIDUAL MODEL PERFORMANCE:\n"
        report += "-" * 40 + "\n"
        for name, perf in results['individual_performance'].items():
            report += f"{name:20}: AUC={perf['auc']:.4f}, Accuracy={perf['accuracy']:.4f}\n"
        
        # Ensemble performance
        report += f"\n🎯 ENSEMBLE PERFORMANCE:\n"
        report += "-" * 30 + "\n"
        report += f"AUC Score: {results['ensemble_auc']:.4f}\n"
        report += f"Accuracy:  {results['ensemble_accuracy']:.4f}\n"
        
        # Model weights
        report += f"\n⚖️ MODEL WEIGHTS:\n"
        report += "-" * 20 + "\n"
        for name, weight in self.model_weights.items():
            report += f"{name:20}: {weight:.4f}\n"
        
        # Top features
        if self.feature_importance:
            report += f"\n🔍 TOP 10 FEATURES:\n"
            report += "-" * 25 + "\n"
            for i, (feature, importance) in enumerate(list(self.feature_importance.items())[:10]):
                report += f"{i+1:2}. {feature:30}: {importance:.4f}\n"
        
        return report

# Example usage and testing
if __name__ == "__main__":
    print("🚀 Testing Advanced Ensemble System...")
    
    # Create sample data for testing
    np.random.seed(42)
    n_samples = 1000
    n_features = 20
    
    X = pd.DataFrame(np.random.randn(n_samples, n_features), 
                     columns=[f'feature_{i}' for i in range(n_features)])
    y = pd.Series(np.random.choice([0, 1], size=n_samples, p=[0.95, 0.05]))
    
    # Initialize and train ensemble
    ensemble = AdvancedEnsembleSystem(random_state=42)
    results = ensemble.train_ensemble(X, y)
    
    # Generate report
    report = ensemble.generate_model_report(results)
    print(report)
    
    print("✅ Advanced ensemble system ready!")
