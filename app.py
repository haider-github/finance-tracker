import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import json

# Page config
st.set_page_config(
    page_title="Finance Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom styling
st.markdown("""
    <style>
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'transactions' not in st.session_state:
    st.session_state.transactions = []
if 'investments' not in st.session_state:
    st.session_state.investments = []
if 'savings_goals' not in st.session_state:
    st.session_state.savings_goals = []
if 'monthly_income' not in st.session_state:
    st.session_state.monthly_income = 0.0

# Sidebar title
st.sidebar.title("💰 Finance Tracker")
st.sidebar.markdown("---")

# Navigation
page = st.sidebar.radio(
    "Navigation",
    ["📊 Overview", "💳 Transactions", "📈 Investments", "🎯 Savings Goals", "📉 Analysis"]
)

# ===================== OVERVIEW PAGE =====================
if page == "📊 Overview":
    st.title("💰 Financial Overview")
    
    # Income setting
    with st.sidebar:
        st.subheader("⚙️ Settings")
        st.session_state.monthly_income = st.number_input(
            "Set Monthly Income",
            value=st.session_state.monthly_income,
            min_value=0.0,
            step=100.0
        )
    
    # Calculate metrics
    total_expenses = sum(t['amount'] for t in st.session_state.transactions)
    portfolio_value = sum(i['amount'] for i in st.session_state.investments)
    net_worth = st.session_state.monthly_income - total_expenses + portfolio_value
    
    # Display metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Monthly Income", f"${st.session_state.monthly_income:,.0f}")
    with col2:
        st.metric("Total Expenses", f"${total_expenses:,.0f}")
    with col3:
        st.metric("Portfolio Value", f"${portfolio_value:,.0f}")
    with col4:
        st.metric("Net Worth", f"${net_worth:,.0f}")
    
    st.markdown("---")
    
    # 12-Month Projection
    st.subheader("📈 12-Month Financial Projection")
    
    # Calculate projections
    months = list(range(1, 13))
    
    # Savings projection
    avg_monthly_expense = total_expenses / max(1, len(st.session_state.transactions)) if st.session_state.transactions else 0
    monthly_savings = st.session_state.monthly_income - avg_monthly_expense
    savings_proj = [monthly_savings * m for m in months]
    
    # Investment projection
    avg_return = np.mean([i['annual_return']/100 for i in st.session_state.investments]) if st.session_state.investments else 0.05
    inv_value = portfolio_value
    inv_proj = []
    for _ in months:
        inv_value *= (1 + avg_return / 12)
        inv_proj.append(inv_value)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=months, y=savings_proj,
        mode='lines+markers',
        name='Projected Savings',
        line=dict(color='#667eea', width=3)
    ))
    fig.add_trace(go.Scatter(
        x=months, y=inv_proj,
        mode='lines+markers',
        name='Portfolio Value',
        line=dict(color='#764ba2', width=3)
    ))
    fig.update_layout(hovermode='x unified', height=400)
    st.plotly_chart(fig, use_container_width=True)

# ===================== TRANSACTIONS PAGE =====================
elif page == "💳 Transactions":
    st.title("💳 Expense Tracking")
    
    with st.form("add_transaction_form"):
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            trans_date = st.date_input("Date")
        with col2:
            trans_category = st.selectbox(
                "Category",
                ["Groceries", "Utilities", "Transport", "Entertainment", "Health", "Other"]
            )
        with col3:
            trans_amount = st.number_input("Amount ($)", min_value=0.0, step=0.01)
        with col4:
            trans_desc = st.text_input("Description")
        
        if st.form_submit_button("➕ Add Expense", use_container_width=True):
            if trans_amount > 0:
                st.session_state.transactions.append({
                    'date': trans_date,
                    'category': trans_category,
                    'amount': trans_amount,
                    'description': trans_desc
                })
                st.success("✅ Expense added successfully!")
            else:
                st.error("❌ Please enter a valid amount")
    
    st.markdown("---")
    
    # Display transactions
    if st.session_state.transactions:
        st.subheader("📋 Recent Transactions")
        
        df = pd.DataFrame(st.session_state.transactions)
        df = df.sort_values('date', ascending=False)
        
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        # Download button
        csv = df.to_csv(index=False)
        st.download_button(
            label="📥 Download CSV",
            data=csv,
            file_name=f"transactions_{datetime.now().date()}.csv",
            mime="text/csv"
        )
    else:
        st.info("📝 No transactions yet. Add one to get started!")

# ===================== INVESTMENTS PAGE =====================
elif page == "📈 Investments":
    st.title("📈 Investment Portfolio")
    
    with st.form("add_investment_form"):
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            inv_name = st.text_input("Investment Name")
        with col2:
            inv_amount = st.number_input("Amount ($)", min_value=0.0, step=100.0)
        with col3:
            inv_type = st.selectbox(
                "Type",
                ["Stock", "Mutual Fund", "ETF", "Bond", "Crypto", "Real Estate"]
            )
        with col4:
            inv_return = st.number_input("Annual Return (%)", value=5.0, step=0.5)
        
        if st.form_submit_button("➕ Add Investment", use_container_width=True):
            if inv_amount > 0 and inv_name:
                st.session_state.investments.append({
                    'name': inv_name,
                    'amount': inv_amount,
                    'type': inv_type,
                    'annual_return': inv_return
                })
                st.success("✅ Investment added successfully!")
            else:
                st.error("❌ Please fill all fields correctly")
    
    st.markdown("---")
    
    if st.session_state.investments:
        # Investment metrics
        total_invested = sum(i['amount'] for i in st.session_state.investments)
        avg_return = np.mean([i['annual_return'] for i in st.session_state.investments])
        projected_gain = sum(i['amount'] * (i['annual_return']/100) for i in st.session_state.investments)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Invested", f"${total_invested:,.0f}")
        with col2:
            st.metric("Avg Annual Return", f"{avg_return:.2f}%")
        with col3:
            st.metric("1-Year Projected Gain", f"${projected_gain:,.0f}")
        
        st.markdown("---")
        
        # Portfolio allocation chart
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📊 Allocation by Type")
            type_data = {}
            for inv in st.session_state.investments:
                type_data[inv['type']] = type_data.get(inv['type'], 0) + inv['amount']
            
            fig_pie = go.Figure(data=[go.Pie(
                labels=list(type_data.keys()),
                values=list(type_data.values()),
                hole=0.3
            )])
            st.plotly_chart(fig_pie, use_container_width=True)
        
        with col2:
            st.subheader("💼 Holdings")
            for inv in st.session_state.investments:
                projected = inv['amount'] * (1 + inv['annual_return']/100)
                with st.expander(f"📌 {inv['name']}"):
                    col_a, col_b = st.columns(2)
                    with col_a:
                        st.write(f"**Type:** {inv['type']}")
                        st.write(f"**Amount:** ${inv['amount']:,.2f}")
                    with col_b:
                        st.write(f"**Annual Return:** {inv['annual_return']}%")
                        st.write(f"**Projected Value:** ${projected:,.2f}")
    else:
        st.info("📈 No investments yet. Start building your portfolio!")

# ===================== SAVINGS GOALS PAGE =====================
elif page == "🎯 Savings Goals":
    st.title("🎯 Savings Goals")
    
    with st.form("add_goal_form"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            goal_name = st.text_input("Goal Name")
        with col2:
            goal_amount = st.number_input("Target Amount ($)", min_value=0.0, step=100.0)
        with col3:
            goal_date = st.date_input("Target Date")
        
        if st.form_submit_button("🎯 Add Goal", use_container_width=True):
            if goal_name and goal_amount > 0:
                st.session_state.savings_goals.append({
                    'name': goal_name,
                    'amount': goal_amount,
                    'date': goal_date,
                    'created': datetime.now()
                })
                st.success("✅ Goal added successfully!")
            else:
                st.error("❌ Please fill all fields correctly")
    
    st.markdown("---")
    
    if st.session_state.savings_goals:
        st.subheader("📍 Your Goals")
        
        for goal in st.session_state.savings_goals:
            days_remaining = (goal['date'] - datetime.now().date()).days
            total_days = (goal['date'] - goal['created'].date()).days
            progress = min(100, max(0, 100 - (days_remaining / max(1, total_days) * 100)))
            months_left = max(1, days_remaining / 30)
            monthly_needed = goal['amount'] / months_left
            
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown(f"### 🎯 {goal['name']}")
                st.write(f"**Target:** ${goal['amount']:,.0f} | **Deadline:** {goal['date']}")
                st.progress(progress / 100)
                st.info(f"💡 Save **${monthly_needed:,.0f}/month** to reach this goal")
            
            with col2:
                st.metric("Days Left", days_remaining)
    else:
        st.info("🎯 No savings goals yet. Create one to stay motivated!")

# ===================== ANALYSIS PAGE =====================
elif page == "📉 Analysis":
    st.title("📊 Financial Analysis")
    
    if st.session_state.transactions:
        df = pd.DataFrame(st.session_state.transactions)
        
        # Calculate metrics
        total_expenses = df['amount'].sum()
        avg_monthly = total_expenses / max(1, len(df.groupby(df['date'].dt.to_period('M'))))
        savings_rate = ((st.session_state.monthly_income - avg_monthly) / st.session_state.monthly_income * 100) if st.session_state.monthly_income > 0 else 0
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Savings Rate", f"{savings_rate:.1f}%", delta="Target: 20%")
        with col2:
            st.metric("Avg Monthly Spend", f"${avg_monthly:,.0f}")
        with col3:
            st.metric("Total Transactions", len(df))
        
        st.markdown("---")
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("💰 Spending by Category")
            category_data = df.groupby('category')['amount'].sum().sort_values(ascending=False)
            fig_cat = px.bar(
                x=category_data.index,
                y=category_data.values,
                labels={'x': 'Category', 'y': 'Amount ($)'},
                color=category_data.values,
                color_continuous_scale='viridis'
            )
            st.plotly_chart(fig_cat, use_container_width=True)
        
        with col2:
            st.subheader("📈 Monthly Spending Trend")
            df['date'] = pd.to_datetime(df['date'])
            monthly = df.groupby(df['date'].dt.to_period('M'))['amount'].sum()
            fig_monthly = px.line(
                x=monthly.index.astype(str),
                y=monthly.values,
                labels={'x': 'Month', 'y': 'Amount ($)'},
                markers=True
            )
            st.plotly_chart(fig_monthly, use_container_width=True)
    else:
        st.info("📝 Add transactions to see analysis!")