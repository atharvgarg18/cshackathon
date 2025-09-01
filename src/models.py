"""
Machine Learning Models for Fraud Detection
Implementation of multiple ML algorithms with ensemble methods
"""

import pandas as pd
import numpy as np
import joblib
import warnings
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score, precision_recall_curve
from sklearn.utils.class_weight import compute_class_weight
from imblearn.over_sampling import SMOTE
from imblearn.under_sampling import RandomUnderSampler
from imblearn.pipeline import Pipeline as ImbPipeline
import xgboost as xgb
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout, BatchNormalization
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
import matplotlib.pyplot as plt
import seaborn as sns

warnings.filterwarnings('ignore')

class FraudDetectionModels:
    def __init__(self, random_state=42):
        """Initialize the fraud detection model collection"""
        self.random_state = random_state
        self.models = {}
        self.model_scores = {}
        self.feature_importance = {}
        self.ensemble_weights = {}
        
    def prepare_data(self, df, test_size=0.2, balance_data=True):
        """Prepare data for training"""
        print("Preparing data for training...")
        
        # Separate features and target
        feature_cols = [col for col in df.columns if col not in [
            'transaction_id', 'user_id', 'timestamp', 'is_fraud'
        ]]
        
        X = df[feature_cols].fillna(0)
        y = df['is_fraud']
        
        print(f"Feature matrix shape: {X.shape}")
        print(f"Class distribution: {y.value_counts().to_dict()}")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=self.random_state, stratify=y
        )
        
        # Handle class imbalance
        if balance_data:
            print("Balancing data using SMOTE...")
            smote = SMOTE(random_state=self.random_state)
            X_train, y_train = smote.fit_resample(X_train, y_train)
            print(f"After balancing: {pd.Series(y_train).value_counts().to_dict()}")
        
        self.feature_names = feature_cols
        return X_train, X_test, y_train, y_test
    
    def train_random_forest(self, X_train, y_train, optimize=True):
        """Train Random Forest model"""
        print("Training Random Forest model...")
        
        if optimize:
            # Grid search for best parameters
            param_grid = {
                'n_estimators': [100, 200, 300],
                'max_depth': [10, 20, None],
                'min_samples_split': [2, 5, 10],
                'min_samples_leaf': [1, 2, 4]
            }
            
            rf = RandomForestClassifier(random_state=self.random_state, n_jobs=-1)
            grid_search = GridSearchCV(rf, param_grid, cv=3, scoring='roc_auc', n_jobs=-1)
            grid_search.fit(X_train, y_train)
            
            self.models['random_forest'] = grid_search.best_estimator_
            print(f"Best RF parameters: {grid_search.best_params_}")
        else:
            # Use default parameters
            self.models['random_forest'] = RandomForestClassifier(
                n_estimators=200,
                max_depth=20,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=self.random_state,
                n_jobs=-1
            )
            self.models['random_forest'].fit(X_train, y_train)
        
        # Store feature importance
        self.feature_importance['random_forest'] = pd.DataFrame({
            'feature': self.feature_names,
            'importance': self.models['random_forest'].feature_importances_
        }).sort_values('importance', ascending=False)
        
        return self.models['random_forest']
    
    def train_xgboost(self, X_train, y_train, optimize=True):
        """Train XGBoost model"""
        print("Training XGBoost model...")
        
        # Calculate class weights
        class_weights = compute_class_weight('balanced', classes=np.unique(y_train), y=y_train)
        weight_ratio = class_weights[1] / class_weights[0]
        
        if optimize:
            param_grid = {
                'n_estimators': [100, 200, 300],
                'max_depth': [3, 6, 9],
                'learning_rate': [0.01, 0.1, 0.2],
                'subsample': [0.8, 0.9, 1.0]
            }
            
            xgb_model = xgb.XGBClassifier(
                random_state=self.random_state,
                scale_pos_weight=weight_ratio,
                use_label_encoder=False,
                eval_metric='logloss'
            )
            
            grid_search = GridSearchCV(xgb_model, param_grid, cv=3, scoring='roc_auc', n_jobs=-1)
            grid_search.fit(X_train, y_train)
            
            self.models['xgboost'] = grid_search.best_estimator_
            print(f"Best XGB parameters: {grid_search.best_params_}")
        else:
            self.models['xgboost'] = xgb.XGBClassifier(
                n_estimators=200,
                max_depth=6,
                learning_rate=0.1,
                subsample=0.9,
                random_state=self.random_state,
                scale_pos_weight=weight_ratio,
                use_label_encoder=False,
                eval_metric='logloss'
            )
            self.models['xgboost'].fit(X_train, y_train)
        
        # Store feature importance
        self.feature_importance['xgboost'] = pd.DataFrame({
            'feature': self.feature_names,
            'importance': self.models['xgboost'].feature_importances_
        }).sort_values('importance', ascending=False)
        
        return self.models['xgboost']
    
    def train_neural_network(self, X_train, y_train, X_val=None, y_val=None):
        """Train Neural Network model using TensorFlow"""
        print("Training Neural Network model...")
        
        # Prepare validation data
        if X_val is None or y_val is None:
            X_train_nn, X_val, y_train_nn, y_val = train_test_split(
                X_train, y_train, test_size=0.2, random_state=self.random_state, stratify=y_train
            )
        else:
            X_train_nn, y_train_nn = X_train, y_train
        
        # Build model
        model = Sequential([
            Dense(128, activation='relu', input_shape=(X_train.shape[1],)),
            BatchNormalization(),
            Dropout(0.3),
            
            Dense(64, activation='relu'),
            BatchNormalization(),
            Dropout(0.3),
            
            Dense(32, activation='relu'),
            BatchNormalization(),
            Dropout(0.2),
            
            Dense(16, activation='relu'),
            Dropout(0.2),
            
            Dense(1, activation='sigmoid')
        ])
        
        # Compile model
        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='binary_crossentropy',
            metrics=['accuracy', 'precision', 'recall']
        )
        
        # Callbacks
        early_stopping = EarlyStopping(
            monitor='val_loss',
            patience=10,
            restore_best_weights=True
        )
        
        lr_scheduler = ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=5,
            min_lr=1e-7
        )
        
        # Calculate class weights
        class_weights = compute_class_weight('balanced', classes=np.unique(y_train), y=y_train)
        class_weight_dict = {0: class_weights[0], 1: class_weights[1]}
        
        # Train model
        history = model.fit(
            X_train_nn, y_train_nn,
            validation_data=(X_val, y_val),
            epochs=100,
            batch_size=256,
            class_weight=class_weight_dict,
            callbacks=[early_stopping, lr_scheduler],
            verbose=0
        )
        
        self.models['neural_network'] = model
        self.training_history = history
        
        return model
    
    def train_logistic_regression(self, X_train, y_train):
        """Train Logistic Regression model"""
        print("Training Logistic Regression model...")
        
        # Calculate class weights
        class_weights = compute_class_weight('balanced', classes=np.unique(y_train), y=y_train)
        class_weight_dict = {0: class_weights[0], 1: class_weights[1]}
        
        self.models['logistic_regression'] = LogisticRegression(
            random_state=self.random_state,
            max_iter=1000,
            class_weight=class_weight_dict
        )
        self.models['logistic_regression'].fit(X_train, y_train)
        
        return self.models['logistic_regression']
    
    def train_gradient_boosting(self, X_train, y_train):
        """Train Gradient Boosting model"""
        print("Training Gradient Boosting model...")
        
        self.models['gradient_boosting'] = GradientBoostingClassifier(
            n_estimators=200,
            learning_rate=0.1,
            max_depth=6,
            random_state=self.random_state
        )
        self.models['gradient_boosting'].fit(X_train, y_train)
        
        # Store feature importance
        self.feature_importance['gradient_boosting'] = pd.DataFrame({
            'feature': self.feature_names,
            'importance': self.models['gradient_boosting'].feature_importances_
        }).sort_values('importance', ascending=False)
        
        return self.models['gradient_boosting']
    
    def evaluate_models(self, X_test, y_test):
        """Evaluate all trained models"""
        print("Evaluating models...")
        
        results = {}
        
        for name, model in self.models.items():
            print(f"\\nEvaluating {name}...")
            
            if name == 'neural_network':
                y_pred_proba = model.predict(X_test)
                y_pred = (y_pred_proba > 0.5).astype(int)
                y_pred_proba = y_pred_proba.flatten()
            else:
                y_pred = model.predict(X_test)
                y_pred_proba = model.predict_proba(X_test)[:, 1]
            
            # Calculate metrics
            auc_score = roc_auc_score(y_test, y_pred_proba)
            
            results[name] = {
                'auc_score': auc_score,
                'classification_report': classification_report(y_test, y_pred, output_dict=True),
                'confusion_matrix': confusion_matrix(y_test, y_pred),
                'y_pred': y_pred,
                'y_pred_proba': y_pred_proba
            }
            
            self.model_scores[name] = auc_score
            
            print(f"AUC Score: {auc_score:.4f}")
            print(f"Classification Report:\\n{classification_report(y_test, y_pred)}")
        
        return results
    
    def create_ensemble_model(self, X_test, y_test, method='weighted_average'):
        """Create ensemble model from trained models"""
        print("Creating ensemble model...")
        
        if method == 'weighted_average':
            # Weight models by their AUC scores
            total_score = sum(self.model_scores.values())
            self.ensemble_weights = {name: score / total_score 
                                   for name, score in self.model_scores.items()}
            
            # Generate ensemble predictions
            ensemble_proba = np.zeros(len(X_test))
            
            for name, model in self.models.items():
                if name == 'neural_network':
                    y_pred_proba = model.predict(X_test).flatten()
                else:
                    y_pred_proba = model.predict_proba(X_test)[:, 1]
                
                ensemble_proba += self.ensemble_weights[name] * y_pred_proba
            
            ensemble_pred = (ensemble_proba > 0.5).astype(int)
            
            # Evaluate ensemble
            ensemble_auc = roc_auc_score(y_test, ensemble_proba)
            
            print(f"Ensemble AUC Score: {ensemble_auc:.4f}")
            print(f"Model weights: {self.ensemble_weights}")
            
            return {
                'predictions': ensemble_pred,
                'probabilities': ensemble_proba,
                'auc_score': ensemble_auc,
                'weights': self.ensemble_weights
            }
    
    def train_all_models(self, df, optimize_hyperparameters=False):
        """Train all models in the pipeline"""
        print("Starting model training pipeline...")
        
        # Prepare data
        X_train, X_test, y_train, y_test = self.prepare_data(df)
        
        # Train individual models
        self.train_random_forest(X_train, y_train, optimize=optimize_hyperparameters)
        self.train_xgboost(X_train, y_train, optimize=optimize_hyperparameters)
        self.train_neural_network(X_train, y_train)
        self.train_logistic_regression(X_train, y_train)
        self.train_gradient_boosting(X_train, y_train)
        
        # Evaluate models
        results = self.evaluate_models(X_test, y_test)
        
        # Create ensemble
        ensemble_results = self.create_ensemble_model(X_test, y_test)
        
        # Store test data for later use
        self.X_test = X_test
        self.y_test = y_test
        
        return results, ensemble_results
    
    def predict_fraud(self, X, use_ensemble=True):
        """Predict fraud for new transactions"""
        if use_ensemble and self.ensemble_weights:
            ensemble_proba = np.zeros(len(X))
            
            for name, model in self.models.items():
                if name == 'neural_network':
                    y_pred_proba = model.predict(X).flatten()
                else:
                    y_pred_proba = model.predict_proba(X)[:, 1]
                
                ensemble_proba += self.ensemble_weights[name] * y_pred_proba
            
            return ensemble_proba, (ensemble_proba > 0.5).astype(int)
        else:
            # Use best performing individual model
            best_model_name = max(self.model_scores.items(), key=lambda x: x[1])[0]
            best_model = self.models[best_model_name]
            
            if best_model_name == 'neural_network':
                proba = best_model.predict(X).flatten()
            else:
                proba = best_model.predict_proba(X)[:, 1]
            
            return proba, (proba > 0.5).astype(int)
    
    def save_models(self, filepath_prefix='../models/fraud_detection'):
        """Save all trained models"""
        print("Saving models...")
        
        for name, model in self.models.items():
            if name == 'neural_network':
                model.save(f'{filepath_prefix}_{name}.h5')
            else:
                joblib.dump(model, f'{filepath_prefix}_{name}.pkl')
        
        # Save ensemble weights and other metadata
        metadata = {
            'model_scores': self.model_scores,
            'ensemble_weights': self.ensemble_weights,
            'feature_names': self.feature_names
        }
        joblib.dump(metadata, f'{filepath_prefix}_metadata.pkl')
        
        print(f"Models saved to {filepath_prefix}_*.pkl/h5")
    
    def load_models(self, filepath_prefix='../models/fraud_detection'):
        """Load saved models"""
        print("Loading models...")
        
        # Load metadata
        metadata = joblib.load(f'{filepath_prefix}_metadata.pkl')
        self.model_scores = metadata['model_scores']
        self.ensemble_weights = metadata['ensemble_weights']
        self.feature_names = metadata['feature_names']
        
        # Load individual models
        model_names = ['random_forest', 'xgboost', 'logistic_regression', 'gradient_boosting']
        
        for name in model_names:
            try:
                self.models[name] = joblib.load(f'{filepath_prefix}_{name}.pkl')
            except FileNotFoundError:
                print(f"Warning: {name} model not found")
        
        # Load neural network
        try:
            self.models['neural_network'] = tf.keras.models.load_model(f'{filepath_prefix}_neural_network.h5')
        except:
            print("Warning: Neural network model not found")
        
        print("Models loaded successfully")
    
    def plot_feature_importance(self, top_n=20):
        """Plot feature importance for tree-based models"""
        fig, axes = plt.subplots(2, 2, figsize=(20, 16))
        axes = axes.ravel()
        
        tree_models = ['random_forest', 'xgboost', 'gradient_boosting']
        
        for i, model_name in enumerate(tree_models):
            if model_name in self.feature_importance:
                top_features = self.feature_importance[model_name].head(top_n)
                
                axes[i].barh(range(len(top_features)), top_features['importance'])
                axes[i].set_yticks(range(len(top_features)))
                axes[i].set_yticklabels(top_features['feature'])
                axes[i].set_title(f'Top {top_n} Features - {model_name.title()}')
                axes[i].set_xlabel('Importance')
        
        plt.tight_layout()
        plt.savefig('../models/feature_importance.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def plot_model_comparison(self):
        """Plot model performance comparison"""
        model_names = list(self.model_scores.keys())
        scores = list(self.model_scores.values())
        
        plt.figure(figsize=(12, 8))
        bars = plt.bar(model_names, scores, color=['skyblue', 'lightgreen', 'coral', 'gold', 'lightpink'])
        plt.title('Model Performance Comparison (AUC Score)', fontsize=16)
        plt.xlabel('Model', fontsize=12)
        plt.ylabel('AUC Score', fontsize=12)
        plt.xticks(rotation=45)
        
        # Add value labels on bars
        for bar, score in zip(bars, scores):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01, 
                    f'{score:.3f}', ha='center', va='bottom', fontsize=10)
        
        plt.ylim(0, 1)
        plt.grid(axis='y', alpha=0.3)
        plt.tight_layout()
        plt.savefig('../models/model_comparison.png', dpi=300, bbox_inches='tight')
        plt.show()

if __name__ == "__main__":
    # Test the model training pipeline
    print("Testing fraud detection models...")
    
    # Load engineered data
    df = pd.read_csv('../data/transactions_engineered.csv')
    
    # Initialize models
    fraud_models = FraudDetectionModels()
    
    # Train all models
    results, ensemble_results = fraud_models.train_all_models(df, optimize_hyperparameters=False)
    
    # Save models
    fraud_models.save_models()
    
    # Plot results
    fraud_models.plot_model_comparison()
    fraud_models.plot_feature_importance()
    
    print("Model training complete!")
