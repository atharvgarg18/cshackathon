"""
Interactive Fraud Detection Dashboard
Streamlit-based dashboard for monitoring fraud detection system
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import time
from datetime import datetime, timedelta
import json
import os
import sys

# Add src directory to path for imports
sys.path.append('../src')

try:
    from src.data_generator import TransactionGenerator
    from src.feature_engineering import FeatureEngineer
    from src.models import FraudDetectionModels
    from src.real_time_monitor import TransactionMonitor
except ImportError:
    st.error("Could not import required modules. Please ensure all dependencies are installed.")
    st.stop()

# Page configuration
st.set_page_config(
    page_title="Fraud Detection Dashboard",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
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

class FraudDashboard:
    def __init__(self):
        """Initialize the fraud detection dashboard"""
        self.initialize_session_state()
        
    def initialize_session_state(self):
        """Initialize Streamlit session state variables"""
        if 'monitor' not in st.session_state:
            st.session_state.monitor = None
        if 'is_monitoring' not in st.session_state:
            st.session_state.is_monitoring = False
        if 'transaction_data' not in st.session_state:
            st.session_state.transaction_data = pd.DataFrame()
        if 'alerts' not in st.session_state:
            st.session_state.alerts = []
    
    def load_data(self):
        """Load transaction data for analysis"""
        try:
            # Try to load existing data
            if os.path.exists('../data/transactions_engineered.csv'):
                df = pd.read_csv('../data/transactions_engineered.csv')
                st.session_state.transaction_data = df
                return df
            else:
                st.warning("No transaction data found. Please generate data first.")
                return pd.DataFrame()
        except Exception as e:
            st.error(f"Error loading data: {str(e)}")
            return pd.DataFrame()
    
    def generate_sample_data(self):
        """Generate sample transaction data"""
        with st.spinner("Generating sample transaction data..."):
            try:
                generator = TransactionGenerator()
                df, profiles = generator.generate_transaction_dataset(
                    num_users=200, 
                    num_transactions=10000, 
                    fraud_rate=0.05
                )
                
                # Engineer features
                fe = FeatureEngineer()
                df_engineered = fe.engineer_features(df, fit=True)
                
                # Save data
                os.makedirs('../data', exist_ok=True)
                df.to_csv('../data/transactions.csv', index=False)
                df_engineered.to_csv('../data/transactions_engineered.csv', index=False)
                
                st.session_state.transaction_data = df_engineered
                st.success("Sample data generated successfully!")
                return df_engineered
                
            except Exception as e:
                st.error(f"Error generating data: {str(e)}")
                return pd.DataFrame()
    
    def display_overview_metrics(self, df):
        """Display key metrics overview"""
        if df.empty:
            return
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_transactions = len(df)
            st.metric("Total Transactions", f"{total_transactions:,}")
        
        with col2:
            fraud_count = df['is_fraud'].sum() if 'is_fraud' in df.columns else 0
            fraud_rate = fraud_count / total_transactions if total_transactions > 0 else 0
            st.metric("Fraud Transactions", f"{fraud_count:,}", f"{fraud_rate:.2%}")
        
        with col3:
            total_amount = df['amount'].sum()
            st.metric("Total Amount", f"${total_amount:,.2f}")
        
        with col4:
            avg_amount = df['amount'].mean()
            st.metric("Average Amount", f"${avg_amount:.2f}")
    
    def plot_fraud_trends(self, df):
        """Plot fraud detection trends"""
        if df.empty or 'timestamp' not in df.columns:
            return
        
        # Convert timestamp to datetime
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['date'] = df['timestamp'].dt.date
        
        # Daily fraud trends
        daily_stats = df.groupby('date').agg({
            'is_fraud': ['count', 'sum'],
            'amount': 'sum'
        }).round(2)
        
        daily_stats.columns = ['total_transactions', 'fraud_transactions', 'total_amount']
        daily_stats['fraud_rate'] = daily_stats['fraud_transactions'] / daily_stats['total_transactions']
        daily_stats = daily_stats.reset_index()
        
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Daily Transactions', 'Daily Fraud Rate', 
                          'Transaction Amounts', 'Hourly Patterns'),
            specs=[[{"secondary_y": True}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"secondary_y": False}]]
        )
        
        # Daily transactions
        fig.add_trace(
            go.Scatter(x=daily_stats['date'], y=daily_stats['total_transactions'],
                      name='Total Transactions', line=dict(color='blue')),
            row=1, col=1
        )
        fig.add_trace(
            go.Scatter(x=daily_stats['date'], y=daily_stats['fraud_transactions'],
                      name='Fraud Transactions', line=dict(color='red')),
            row=1, col=1
        )
        
        # Daily fraud rate
        fig.add_trace(
            go.Scatter(x=daily_stats['date'], y=daily_stats['fraud_rate'],
                      name='Fraud Rate', line=dict(color='orange')),
            row=1, col=2
        )
        
        # Amount distribution
        fig.add_trace(
            go.Histogram(x=df[df['is_fraud']==0]['amount'], name='Normal', 
                        opacity=0.7, nbinsx=50),
            row=2, col=1
        )
        fig.add_trace(
            go.Histogram(x=df[df['is_fraud']==1]['amount'], name='Fraud', 
                        opacity=0.7, nbinsx=50),
            row=2, col=1
        )
        
        # Hourly patterns
        hourly_fraud = df.groupby('hour_of_day')['is_fraud'].agg(['count', 'sum']).reset_index()
        hourly_fraud['fraud_rate'] = hourly_fraud['sum'] / hourly_fraud['count']
        
        fig.add_trace(
            go.Bar(x=hourly_fraud['hour_of_day'], y=hourly_fraud['fraud_rate'],
                   name='Hourly Fraud Rate'),
            row=2, col=2
        )
        
        fig.update_layout(height=600, showlegend=True, title_text="Fraud Detection Analytics")
        st.plotly_chart(fig, use_container_width=True)
    
    def plot_feature_analysis(self, df):
        """Plot feature analysis for fraud detection"""
        if df.empty:
            return
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Merchant category analysis
            if 'merchant_category' in df.columns:
                merchant_fraud = df.groupby('merchant_category')['is_fraud'].agg(['count', 'sum']).reset_index()
                merchant_fraud['fraud_rate'] = merchant_fraud['sum'] / merchant_fraud['count']
                merchant_fraud = merchant_fraud.sort_values('fraud_rate', ascending=True)
                
                fig = px.bar(merchant_fraud, x='fraud_rate', y='merchant_category',
                           title='Fraud Rate by Merchant Category',
                           labels={'fraud_rate': 'Fraud Rate', 'merchant_category': 'Merchant Category'})
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Location analysis
            if 'region' in df.columns:
                location_fraud = df.groupby('region')['is_fraud'].agg(['count', 'sum']).reset_index()
                location_fraud['fraud_rate'] = location_fraud['sum'] / location_fraud['count']
                
                fig = px.pie(location_fraud, values='count', names='region',
                           title='Transaction Distribution by Region')
                st.plotly_chart(fig, use_container_width=True)
    
    def display_real_time_monitoring(self):
        """Display real-time monitoring interface"""
        st.header("🔍 Real-time Transaction Monitoring")
        
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            if st.button("Start Monitoring", disabled=st.session_state.is_monitoring):
                try:
                    st.session_state.monitor = TransactionMonitor()
                    st.session_state.monitor.start_monitoring()
                    st.session_state.is_monitoring = True
                    st.success("Monitoring started!")
                except Exception as e:
                    st.error(f"Error starting monitoring: {str(e)}")
        
        with col2:
            if st.button("Stop Monitoring", disabled=not st.session_state.is_monitoring):
                if st.session_state.monitor:
                    st.session_state.monitor.stop_monitoring()
                    st.session_state.is_monitoring = False
                    st.success("Monitoring stopped!")
        
        with col3:
            if st.button("Simulate Transactions"):
                if st.session_state.monitor and st.session_state.is_monitoring:
                    with st.spinner("Simulating transactions..."):
                        st.session_state.monitor.simulate_transaction_stream(
                            num_transactions=20, delay=0.1
                        )
                        time.sleep(2)
                    st.success("Simulation completed!")
                else:
                    st.warning("Please start monitoring first!")
        
        # Display monitoring statistics
        if st.session_state.monitor and st.session_state.is_monitoring:
            stats = st.session_state.monitor.get_statistics()
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Processed", stats['total_transactions'])
            with col2:
                st.metric("Flagged", stats['flagged_transactions'])
            with col3:
                st.metric("High Risk", stats['high_risk_transactions'])
            with col4:
                st.metric("Avg Processing Time", f"{stats['avg_processing_time']:.4f}s")
    
    def display_alerts(self):
        """Display fraud alerts"""
        st.header("🚨 Fraud Alerts")
        
        if st.session_state.monitor:
            alerts = st.session_state.monitor.get_alerts(limit=10)
            
            if alerts:
                for alert in alerts:
                    risk_level = alert['risk_level']
                    css_class = f"alert-{risk_level.lower()}"
                    
                    st.markdown(f"""
                    <div class="{css_class}">
                        <h4>🚨 {risk_level} RISK ALERT</h4>
                        <p><strong>Transaction ID:</strong> {alert['transaction_id']}</p>
                        <p><strong>User ID:</strong> {alert['user_id']}</p>
                        <p><strong>Amount:</strong> ${alert['amount']:,.2f}</p>
                        <p><strong>Fraud Probability:</strong> {alert['fraud_probability']:.1%}</p>
                        <p><strong>Time:</strong> {alert['alert_time']}</p>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No recent alerts")
        else:
            st.info("Start monitoring to see alerts")
    
    def display_model_performance(self):
        """Display model performance metrics"""
        st.header("📊 Model Performance")
        
        # Load model results if available
        try:
            # This would typically load saved model performance metrics
            # For demo purposes, we'll create sample metrics
            models = ['Random Forest', 'XGBoost', 'Neural Network', 'Logistic Regression', 'Ensemble']
            auc_scores = [0.95, 0.97, 0.93, 0.89, 0.98]
            precision = [0.92, 0.94, 0.90, 0.87, 0.95]
            recall = [0.88, 0.91, 0.89, 0.85, 0.92]
            
            performance_df = pd.DataFrame({
                'Model': models,
                'AUC Score': auc_scores,
                'Precision': precision,
                'Recall': recall
            })
            
            # Performance comparison chart
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=performance_df['Model'],
                y=performance_df['AUC Score'],
                mode='lines+markers',
                name='AUC Score',
                line=dict(color='blue')
            ))
            
            fig.add_trace(go.Scatter(
                x=performance_df['Model'],
                y=performance_df['Precision'],
                mode='lines+markers',
                name='Precision',
                line=dict(color='green')
            ))
            
            fig.add_trace(go.Scatter(
                x=performance_df['Model'],
                y=performance_df['Recall'],
                mode='lines+markers',
                name='Recall',
                line=dict(color='red')
            ))
            
            fig.update_layout(
                title='Model Performance Comparison',
                xaxis_title='Model',
                yaxis_title='Score',
                yaxis=dict(range=[0, 1])
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Performance table
            st.subheader("Detailed Performance Metrics")
            st.dataframe(performance_df, use_container_width=True)
            
        except Exception as e:
            st.error(f"Error loading model performance: {str(e)}")
    
    def display_transaction_search(self, df):
        """Display transaction search and details"""
        st.header("🔍 Transaction Search")
        
        if df.empty:
            st.warning("No transaction data available")
            return
        
        # Search filters
        col1, col2, col3 = st.columns(3)
        
        with col1:
            search_id = st.text_input("Transaction ID")
        
        with col2:
            user_filter = st.text_input("User ID")
        
        with col3:
            fraud_filter = st.selectbox("Fraud Status", ["All", "Fraud", "Normal"])
        
        # Filter data
        filtered_df = df.copy()
        
        if search_id:
            filtered_df = filtered_df[filtered_df['transaction_id'].str.contains(search_id, na=False)]
        
        if user_filter:
            filtered_df = filtered_df[filtered_df['user_id'].str.contains(user_filter, na=False)]
        
        if fraud_filter != "All":
            fraud_value = 1 if fraud_filter == "Fraud" else 0
            filtered_df = filtered_df[filtered_df['is_fraud'] == fraud_value]
        
        # Display results
        st.subheader(f"Search Results ({len(filtered_df)} transactions)")
        
        if not filtered_df.empty:
            # Display key columns
            display_cols = ['transaction_id', 'user_id', 'amount', 'merchant_category', 
                          'location', 'timestamp', 'is_fraud']
            display_cols = [col for col in display_cols if col in filtered_df.columns]
            
            st.dataframe(filtered_df[display_cols].head(100), use_container_width=True)
            
            # Transaction details
            if len(filtered_df) > 0:
                selected_transaction = st.selectbox("Select transaction for details", 
                                                  filtered_df['transaction_id'].tolist())
                
                if selected_transaction:
                    transaction_details = filtered_df[
                        filtered_df['transaction_id'] == selected_transaction
                    ].iloc[0]
                    
                    st.subheader("Transaction Details")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Transaction ID:** {transaction_details['transaction_id']}")
                        st.write(f"**User ID:** {transaction_details['user_id']}")
                        st.write(f"**Amount:** ${transaction_details['amount']:,.2f}")
                        st.write(f"**Merchant Category:** {transaction_details.get('merchant_category', 'N/A')}")
                        st.write(f"**Location:** {transaction_details.get('location', 'N/A')}")
                    
                    with col2:
                        st.write(f"**Timestamp:** {transaction_details['timestamp']}")
                        fraud_status = "🚨 FRAUD" if transaction_details['is_fraud'] else "✅ NORMAL"
                        st.write(f"**Status:** {fraud_status}")
                        
                        # Show additional engineered features if available
                        feature_cols = [col for col in transaction_details.index 
                                      if col.endswith('_encoded') or col.startswith('user_') 
                                      or col.startswith('amount_')]
                        
                        if feature_cols:
                            st.write("**Engineered Features:**")
                            for col in feature_cols[:5]:  # Show first 5 features
                                st.write(f"  - {col}: {transaction_details[col]:.4f}")
    
    def run(self):
        """Main dashboard function"""
        st.title("🔍 AI Fraud Detection System Dashboard")
        st.markdown("Real-time transaction monitoring and fraud detection analytics")
        
        # Sidebar navigation
        st.sidebar.title("Navigation")
        page = st.sidebar.selectbox("Choose a page", [
            "Overview", 
            "Real-time Monitoring", 
            "Analytics", 
            "Model Performance", 
            "Transaction Search", 
            "Alerts"
        ])
        
        # Data management
        st.sidebar.header("Data Management")
        if st.sidebar.button("Generate Sample Data"):
            self.generate_sample_data()
        
        if st.sidebar.button("Reload Data"):
            self.load_data()
        
        # Load data
        df = self.load_data()
        
        # Page routing
        if page == "Overview":
            st.header("📈 System Overview")
            self.display_overview_metrics(df)
            if not df.empty:
                self.plot_fraud_trends(df)
        
        elif page == "Real-time Monitoring":
            self.display_real_time_monitoring()
        
        elif page == "Analytics":
            st.header("📊 Fraud Analytics")
            if not df.empty:
                self.plot_feature_analysis(df)
            else:
                st.warning("No data available for analysis")
        
        elif page == "Model Performance":
            self.display_model_performance()
        
        elif page == "Transaction Search":
            self.display_transaction_search(df)
        
        elif page == "Alerts":
            self.display_alerts()
        
        # Footer
        st.markdown("---")
        st.markdown("*Fraud Detection System v1.0 - Built with Streamlit and Machine Learning*")

if __name__ == "__main__":
    dashboard = FraudDashboard()
    dashboard.run()
