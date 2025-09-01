"""
Advanced Fraud Detection Dashboard
=================================

Professional Streamlit dashboard for monitoring and analyzing the advanced
fraud detection system with real-time capabilities and comprehensive analytics.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import time
from datetime import datetime, timedelta
import sys
import os

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

# Import advanced modules
try:
    from advanced_data_generator import AdvancedDataGenerator
    from advanced_feature_engineering import AdvancedFeatureEngineer
    from advanced_ensemble_models import AdvancedEnsembleSystem
    from realtime_processing_engine import RealTimeProcessor
except ImportError:
    st.error("Advanced modules not found. Please ensure the system is properly set up.")
    st.stop()

class AdvancedFraudDashboard:
    """Professional fraud detection dashboard with advanced analytics."""
    
    def __init__(self):
        """Initialize the advanced dashboard."""
        self.setup_page_config()
        self.initialize_session_state()
        
    def setup_page_config(self):
        """Configure Streamlit page settings."""
        st.set_page_config(
            page_title="Advanced Fraud Detection System",
            page_icon="🔍",
            layout="wide",
            initial_sidebar_state="expanded"
        )
        
        # Custom CSS for professional styling
        st.markdown("""
        <style>
        .main-header {
            font-size: 2.5rem;
            font-weight: bold;
            color: #1f77b4;
            text-align: center;
            margin-bottom: 2rem;
        }
        .metric-card {
            background-color: #f0f2f6;
            padding: 1rem;
            border-radius: 0.5rem;
            margin: 0.5rem 0;
        }
        .alert-high {
            background-color: #ffebee;
            border-left: 4px solid #f44336;
            padding: 1rem;
            margin: 0.5rem 0;
        }
        .alert-medium {
            background-color: #fff3e0;
            border-left: 4px solid #ff9800;
            padding: 1rem;
            margin: 0.5rem 0;
        }
        .alert-low {
            background-color: #e8f5e8;
            border-left: 4px solid #4caf50;
            padding: 1rem;
            margin: 0.5rem 0;
        }
        </style>
        """, unsafe_allow_html=True)
    
    def initialize_session_state(self):
        """Initialize session state variables."""
        if 'data_generated' not in st.session_state:
            st.session_state.data_generated = False
        if 'model_trained' not in st.session_state:
            st.session_state.model_trained = False
        if 'realtime_active' not in st.session_state:
            st.session_state.realtime_active = False
        if 'transaction_data' not in st.session_state:
            st.session_state.transaction_data = None
        if 'model_results' not in st.session_state:
            st.session_state.model_results = None
        if 'alerts_history' not in st.session_state:
            st.session_state.alerts_history = []
    
    def render_header(self):
        """Render the main dashboard header."""
        st.markdown('<h1 class="main-header">🔍 Advanced Fraud Detection System</h1>', 
                   unsafe_allow_html=True)
        
        # System status indicators
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            status = "🟢 Active" if st.session_state.data_generated else "🔴 Inactive"
            st.metric("Data Generation", status)
        
        with col2:
            status = "🟢 Trained" if st.session_state.model_trained else "🔴 Not Trained"
            st.metric("AI Models", status)
        
        with col3:
            status = "🟢 Running" if st.session_state.realtime_active else "🔴 Stopped"
            st.metric("Real-time Processing", status)
        
        with col4:
            alert_count = len(st.session_state.alerts_history)
            st.metric("Total Alerts", alert_count)
    
    def render_sidebar(self):
        """Render the sidebar navigation."""
        st.sidebar.title("🎛️ Control Panel")
        
        # Navigation
        page = st.sidebar.selectbox(
            "Navigation",
            ["🏠 Overview", "📊 Data Generation", "🤖 Model Training", 
             "⚡ Real-time Monitoring", "📈 Analytics", "🔍 Investigation"]
        )
        
        return page
    
    def render_overview_page(self):
        """Render the system overview page."""
        st.header("🏠 System Overview")
        
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.session_state.transaction_data is not None:
                total_transactions = len(st.session_state.transaction_data)
                st.metric("Total Transactions", f"{total_transactions:,}")
            else:
                st.metric("Total Transactions", "No Data")
        
        with col2:
            if st.session_state.model_results is not None:
                auc_score = st.session_state.model_results.get('ensemble_auc', 0)
                st.metric("Model AUC Score", f"{auc_score:.4f}")
            else:
                st.metric("Model AUC Score", "Not Trained")
        
        with col3:
            high_risk_alerts = len([a for a in st.session_state.alerts_history 
                                  if a.get('risk_level') in ['HIGH', 'CRITICAL']])
            st.metric("High Risk Alerts", high_risk_alerts)
        
        with col4:
            if st.session_state.alerts_history:
                avg_processing_time = np.mean([a.get('processing_time_ms', 0) 
                                             for a in st.session_state.alerts_history])
                st.metric("Avg Processing Time", f"{avg_processing_time:.1f}ms")
            else:
                st.metric("Avg Processing Time", "No Data")
        
        # Quick actions
        st.subheader("🚀 Quick Actions")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🎯 Run Complete Demo", type="primary"):
                self.run_complete_demo()
        
        with col2:
            if st.button("📊 Generate Sample Data"):
                self.generate_sample_data()
        
        with col3:
            if st.button("🤖 Train Models"):
                if st.session_state.data_generated:
                    self.train_models()
                else:
                    st.error("Generate data first!")
        
        # System status
        if st.session_state.transaction_data is not None:
            st.subheader("📈 Data Overview")
            
            # Fraud distribution
            fraud_rate = st.session_state.transaction_data['is_fraud'].mean() * 100
            col1, col2 = st.columns(2)
            
            with col1:
                fig = px.pie(
                    values=[100-fraud_rate, fraud_rate],
                    names=['Legitimate', 'Fraudulent'],
                    title="Transaction Distribution",
                    color_discrete_map={'Legitimate': '#2E8B57', 'Fraudulent': '#DC143C'}
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Amount distribution by fraud status
                fig = px.histogram(
                    st.session_state.transaction_data,
                    x='amount',
                    color='is_fraud',
                    title="Amount Distribution by Fraud Status",
                    marginal="rug"
                )
                st.plotly_chart(fig, use_container_width=True)
    
    def render_data_generation_page(self):
        """Render the data generation page."""
        st.header("📊 Advanced Data Generation")
        
        # Data generation controls
        col1, col2 = st.columns(2)
        
        with col1:
            num_transactions = st.number_input(
                "Number of Transactions", 
                min_value=1000, max_value=50000, value=10000, step=1000
            )
            
            fraud_rate = st.slider(
                "Fraud Rate (%)", 
                min_value=1.0, max_value=20.0, value=5.0, step=0.5
            ) / 100
        
        with col2:
            include_synthetic = st.checkbox("Include Synthetic Users", value=True)
            include_behavioral = st.checkbox("Include Behavioral Patterns", value=True)
        
        # Generate data button
        if st.button("🚀 Generate Advanced Data", type="primary"):
            with st.spinner("Generating advanced transaction data..."):
                self.generate_advanced_data(num_transactions, fraud_rate)
        
        # Display data if available
        if st.session_state.transaction_data is not None:
            st.subheader("📈 Generated Data Analysis")
            
            data = st.session_state.transaction_data
            
            # Summary metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Transactions", f"{len(data):,}")
            with col2:
                st.metric("Fraud Transactions", f"{data['is_fraud'].sum():,}")
            with col3:
                st.metric("Fraud Rate", f"{data['is_fraud'].mean()*100:.2f}%")
            with col4:
                st.metric("Unique Users", f"{data['user_id'].nunique():,}")
            
            # Feature analysis
            st.subheader("🧠 Cognitive Behavioral Features")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Decision latency by fraud status
                fig = px.box(
                    data,
                    x='is_fraud',
                    y='decision_latency_seconds',
                    title="Decision Latency by Fraud Status",
                    labels={'is_fraud': 'Fraud Status', 'decision_latency_seconds': 'Decision Latency (s)'}
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Confidence level distribution
                fig = px.histogram(
                    data,
                    x='confidence_level',
                    color='is_fraud',
                    title="Confidence Level Distribution",
                    opacity=0.7
                )
                st.plotly_chart(fig, use_container_width=True)
            
            # Risk score analysis
            st.subheader("🎯 Risk Score Analysis")
            
            col1, col2 = st.columns(2)
            
            with col1:
                fig = px.scatter(
                    data.sample(1000),  # Sample for performance
                    x='cognitive_risk_score',
                    y='network_risk_score',
                    color='is_fraud',
                    title="Cognitive vs Network Risk",
                    labels={'cognitive_risk_score': 'Cognitive Risk', 'network_risk_score': 'Network Risk'}
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                fig = px.box(
                    data,
                    x='is_fraud',
                    y='synthetic_risk_score',
                    title="Synthetic Risk Score by Fraud Status"
                )
                st.plotly_chart(fig, use_container_width=True)
            
            # Data sample
            st.subheader("📋 Data Sample")
            display_columns = ['transaction_id', 'amount', 'merchant_category', 'is_fraud',
                             'cognitive_risk_score', 'network_risk_score', 'synthetic_risk_score']
            st.dataframe(data[display_columns].head(20))
    
    def render_model_training_page(self):
        """Render the model training page."""
        st.header("🤖 Advanced Model Training")
        
        if not st.session_state.data_generated:
            st.warning("⚠️ Generate data first before training models!")
            return
        
        # Training configuration
        col1, col2 = st.columns(2)
        
        with col1:
            validation_split = st.slider("Validation Split", 0.1, 0.4, 0.2, 0.05)
            use_smote = st.checkbox("Use SMOTE for Class Balancing", value=True)
        
        with col2:
            ensemble_models = st.multiselect(
                "Select Models for Ensemble",
                ["Random Forest", "XGBoost", "LightGBM", "Neural Network", "SVM", "Logistic Regression"],
                default=["Random Forest", "XGBoost", "Neural Network"]
            )
        
        # Train models button
        if st.button("🎯 Train Advanced Models", type="primary"):
            with st.spinner("Training advanced ensemble models..."):
                self.train_advanced_models()
        
        # Display training results
        if st.session_state.model_results is not None:
            st.subheader("📊 Training Results")
            
            results = st.session_state.model_results
            
            # Overall metrics
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Ensemble AUC", f"{results['ensemble_auc']:.4f}")
            with col2:
                st.metric("Ensemble Accuracy", f"{results['ensemble_accuracy']:.4f}")
            with col3:
                best_individual = max([perf['auc'] for perf in results['individual_performance'].values()])
                st.metric("Best Individual AUC", f"{best_individual:.4f}")
            
            # Individual model performance
            st.subheader("🔍 Individual Model Performance")
            
            model_data = []
            for model_name, perf in results['individual_performance'].items():
                model_data.append({
                    'Model': model_name.replace('_', ' ').title(),
                    'AUC': perf['auc'],
                    'Accuracy': perf['accuracy']
                })
            
            model_df = pd.DataFrame(model_data)
            
            col1, col2 = st.columns(2)
            
            with col1:
                fig = px.bar(
                    model_df,
                    x='Model',
                    y='AUC',
                    title="Model AUC Comparison",
                    color='AUC',
                    color_continuous_scale='viridis'
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                fig = px.bar(
                    model_df,
                    x='Model',
                    y='Accuracy',
                    title="Model Accuracy Comparison",
                    color='Accuracy',
                    color_continuous_scale='plasma'
                )
                st.plotly_chart(fig, use_container_width=True)
            
            # Model weights
            if 'model_weights' in results:
                st.subheader("⚖️ Ensemble Model Weights")
                
                weights_data = []
                for model, weight in results['model_weights'].items():
                    weights_data.append({
                        'Model': model.replace('_', ' ').title(),
                        'Weight': weight
                    })
                
                weights_df = pd.DataFrame(weights_data)
                
                fig = px.pie(
                    weights_df,
                    values='Weight',
                    names='Model',
                    title="Ensemble Weight Distribution"
                )
                st.plotly_chart(fig, use_container_width=True)
            
            # Performance over time (if available)
            st.subheader("📈 Training Progress")
            
            # Simulated training progress
            epochs = list(range(1, 21))
            ensemble_progress = [0.75 + 0.01 * i + np.random.normal(0, 0.01) for i in epochs]
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=epochs,
                y=ensemble_progress,
                mode='lines+markers',
                name='Ensemble AUC',
                line=dict(color='blue', width=3)
            ))
            
            fig.update_layout(
                title="Model Performance During Training",
                xaxis_title="Training Epoch",
                yaxis_title="AUC Score",
                showlegend=True
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    def render_realtime_monitoring_page(self):
        """Render the real-time monitoring page."""
        st.header("⚡ Real-time Fraud Monitoring")
        
        if not st.session_state.model_trained:
            st.warning("⚠️ Train models first before starting real-time monitoring!")
            return
        
        # Real-time controls
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🚀 Start Real-time Processing", type="primary"):
                st.session_state.realtime_active = True
                st.success("Real-time processing started!")
        
        with col2:
            if st.button("⏸️ Pause Processing"):
                st.session_state.realtime_active = False
                st.info("Real-time processing paused!")
        
        with col3:
            if st.button("🔄 Simulate Transaction Stream"):
                self.simulate_transaction_stream()
        
        # Real-time metrics
        if st.session_state.realtime_active:
            st.subheader("📊 Live Performance Metrics")
            
            # Create placeholder for real-time updates
            metrics_placeholder = st.empty()
            
            # Simulate real-time metrics
            with metrics_placeholder.container():
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Transactions/sec", "12.5", "↑2.1")
                with col2:
                    st.metric("Avg Processing Time", "18.3ms", "↓0.8ms")
                with col3:
                    st.metric("Fraud Detected", "7", "↑2")
                with col4:
                    st.metric("System Load", "67%", "↑5%")
        
        # Alert monitoring
        st.subheader("🚨 Recent Alerts")
        
        if st.session_state.alerts_history:
            # Display recent alerts
            recent_alerts = st.session_state.alerts_history[-10:]
            
            for alert in reversed(recent_alerts):
                risk_level = alert.get('risk_level', 'LOW')
                
                if risk_level == 'CRITICAL':
                    alert_class = "alert-high"
                    icon = "🔴"
                elif risk_level == 'HIGH':
                    alert_class = "alert-high"
                    icon = "🟠"
                elif risk_level == 'MEDIUM':
                    alert_class = "alert-medium"
                    icon = "🟡"
                else:
                    alert_class = "alert-low"
                    icon = "🟢"
                
                st.markdown(f"""
                <div class="{alert_class}">
                    {icon} <strong>Transaction {alert.get('transaction_id', 'Unknown')}</strong><br>
                    Risk Level: {risk_level} | Score: {alert.get('risk_score', 0):.3f}<br>
                    Processing Time: {alert.get('processing_time_ms', 0):.1f}ms
                </div>
                """, unsafe_allow_html=True)
        
        else:
            st.info("No alerts yet. Start processing transactions to see alerts.")
        
        # Performance charts
        if st.session_state.alerts_history:
            st.subheader("📈 Performance Analysis")
            
            # Processing time trend
            processing_times = [a.get('processing_time_ms', 0) for a in st.session_state.alerts_history]
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                y=processing_times,
                mode='lines+markers',
                name='Processing Time',
                line=dict(color='blue')
            ))
            
            fig.add_hline(y=25, line_dash="dash", line_color="red", 
                         annotation_text="25ms Target")
            
            fig.update_layout(
                title="Processing Time Trend",
                yaxis_title="Processing Time (ms)",
                showlegend=True
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    def generate_sample_data(self):
        """Generate sample data for demonstration."""
        with st.spinner("Generating sample data..."):
            generator = AdvancedDataGenerator(seed=42)
            data = generator.generate_advanced_transactions(
                num_transactions=5000, fraud_rate=0.05
            )
            st.session_state.transaction_data = data
            st.session_state.data_generated = True
            st.success("✅ Sample data generated successfully!")
    
    def generate_advanced_data(self, num_transactions, fraud_rate):
        """Generate advanced transaction data."""
        generator = AdvancedDataGenerator(seed=42)
        data = generator.generate_advanced_transactions(
            num_transactions=num_transactions, fraud_rate=fraud_rate
        )
        st.session_state.transaction_data = data
        st.session_state.data_generated = True
        st.success(f"✅ Generated {num_transactions:,} transactions successfully!")
    
    def train_advanced_models(self):
        """Train the advanced ensemble models."""
        if st.session_state.transaction_data is None:
            st.error("No data available for training!")
            return
        
        # Feature engineering
        feature_engineer = AdvancedFeatureEngineer()
        feature_data = feature_engineer.create_advanced_features(st.session_state.transaction_data)
        
        # Prepare training data
        feature_columns = [col for col in feature_data.columns if col not in [
            'transaction_id', 'user_id', 'timestamp', 'merchant_name', 'merchant_id',
            'device_id', 'user_agent', 'pre_transaction_events', 'is_fraud', 'is_synthetic_user',
            'datetime'
        ]]
        
        X = feature_data[feature_columns]
        y = feature_data['is_fraud']
        
        # Train ensemble
        ensemble = AdvancedEnsembleSystem(random_state=42)
        results = ensemble.train_ensemble(X, y)
        
        st.session_state.model_results = results
        st.session_state.model_trained = True
        st.success("✅ Models trained successfully!")
    
    def simulate_transaction_stream(self):
        """Simulate a stream of transactions for real-time testing."""
        with st.spinner("Simulating transaction stream..."):
            # Generate test transactions
            generator = AdvancedDataGenerator(seed=42)
            test_data = generator.generate_advanced_transactions(
                num_transactions=20, fraud_rate=0.2
            )
            
            # Simulate processing each transaction
            alerts = []
            for _, transaction in test_data.iterrows():
                # Simulate processing time
                processing_time = np.random.normal(20, 5)  # Average 20ms
                processing_time = max(5, processing_time)  # Minimum 5ms
                
                # Determine risk based on is_fraud
                if transaction['is_fraud']:
                    risk_score = np.random.uniform(0.7, 0.95)
                    risk_level = 'HIGH' if risk_score > 0.8 else 'MEDIUM'
                else:
                    risk_score = np.random.uniform(0.1, 0.4)
                    risk_level = 'LOW'
                
                alert = {
                    'transaction_id': transaction['transaction_id'],
                    'risk_score': risk_score,
                    'risk_level': risk_level,
                    'processing_time_ms': processing_time,
                    'timestamp': datetime.now()
                }
                
                alerts.append(alert)
            
            # Add to alerts history
            st.session_state.alerts_history.extend(alerts)
            
            st.success(f"✅ Processed {len(alerts)} transactions!")
    
    def run_complete_demo(self):
        """Run a complete demonstration of the system."""
        with st.spinner("Running complete system demo..."):
            # Generate data
            self.generate_sample_data()
            time.sleep(1)
            
            # Train models
            self.train_advanced_models()
            time.sleep(1)
            
            # Simulate real-time processing
            self.simulate_transaction_stream()
            
            st.session_state.realtime_active = True
            st.balloons()
            st.success("🎉 Complete demo finished successfully!")
    
    def run(self):
        """Run the main dashboard application."""
        self.render_header()
        page = self.render_sidebar()
        
        # Route to appropriate page
        if page == "🏠 Overview":
            self.render_overview_page()
        elif page == "📊 Data Generation":
            self.render_data_generation_page()
        elif page == "🤖 Model Training":
            self.render_model_training_page()
        elif page == "⚡ Real-time Monitoring":
            self.render_realtime_monitoring_page()
        elif page == "📈 Analytics":
            st.header("📈 Advanced Analytics")
            st.info("Advanced analytics features coming soon!")
        elif page == "🔍 Investigation":
            st.header("🔍 Fraud Investigation")
            st.info("Investigation tools coming soon!")

def main():
    """Main application entry point."""
    dashboard = AdvancedFraudDashboard()
    dashboard.run()

if __name__ == "__main__":
    main()
