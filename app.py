
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date
import database

database.create_table()

st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💰",
    layout="wide"
)

st.title("💰 Smart Expense Tracker")
st.write("Track your daily expenses and manage your money.")

# Fetch expense records
expenses = database.get_expenses()

if expenses:
    df = pd.DataFrame(
        expenses,
        columns=["ID", "Amount", "Category", "Date", "Description"]
    )
    df["Date"] = pd.to_datetime(df["Date"])
else:
    df = pd.DataFrame(
        columns=["ID", "Amount", "Category", "Date", "Description"]
    )

# Monthly filtering
today = date.today()
current_month = today.strftime("%Y-%m")

if not df.empty:
    monthly_df = df[
        (df["Date"].dt.month == today.month) &
        (df["Date"].dt.year == today.year)
    ].copy()
else:
    monthly_df = df.copy()

# Dashboard
st.header("📊 Expense Dashboard")

total_expense = df["Amount"].sum()
monthly_expense = monthly_df["Amount"].sum()
expense_count = len(df)

if not df.empty:
    highest_category = (
        df.groupby("Category")["Amount"].sum().idxmax()
    )
else:
    highest_category = "None"

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Expenses", f"₹{total_expense:,.2f}")
col2.metric("This Month", f"₹{monthly_expense:,.2f}")
col3.metric("Highest Category", highest_category)
col4.metric("Number of Expenses", expense_count)

st.divider()

# Monthly Budget Management
st.header("🎯 Monthly Budget Management")

current_budget = database.get_budget(current_month)

with st.form("budget_form"):
    new_budget = st.number_input(
        "Set Your Monthly Budget (₹)",
        min_value=0.0,
        value=float(current_budget),
        step=500.0
    )

    budget_submitted = st.form_submit_button("Save Budget")

    if budget_submitted:
        if new_budget > 0:
            database.set_budget(current_month, new_budget)
            st.success("Monthly budget saved successfully!")
            st.rerun()
        else:
            st.error("Please enter a budget greater than zero.")

# Display budget details
current_budget = database.get_budget(current_month)

if current_budget > 0:

    remaining_budget = current_budget - monthly_expense

    st.subheader("Your Budget Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric("Monthly Budget", f"₹{current_budget:,.2f}")
    col2.metric("Amount Spent", f"₹{monthly_expense:,.2f}")
    col3.metric("Remaining Budget", f"₹{remaining_budget:,.2f}")

    progress = min(monthly_expense / current_budget, 1.0)

    st.progress(progress)

    if monthly_expense > current_budget:
        st.error("⚠️ You have exceeded your monthly budget!")
    elif monthly_expense == current_budget:
        st.warning("You have used your entire monthly budget.")
    else:
        st.success(
            f"You have used {progress * 100:.1f}% of your budget."
        )

else:
    st.info("Set your monthly budget to start tracking your spending.")

st.divider()

# Add expense form
st.header("➕ Add New Expense")

with st.form("expense_form"):

    amount = st.number_input(
        "Enter Amount (₹)",
        min_value=0.0,
        step=10.0
    )

    category = st.selectbox(
        "Select Category",
        ["Food", "Travel", "Shopping",
         "Education", "Bills", "Health", "Other"]
    )

    expense_date = st.date_input(
        "Expense Date",
        value=date.today()
    )

    description = st.text_input("Description")

    submitted = st.form_submit_button("Add Expense")

    if submitted:
        if amount > 0:
            database.add_expense(
                amount,
                category,
                str(expense_date),
                description
            )

            st.success("Expense added successfully!")
            st.rerun()
        else:
            st.error("Please enter an amount greater than zero.")

st.divider()

# Spending Analysis
st.header("📈 Spending Analysis")

if not df.empty:

    category_data = (
        df.groupby("Category", as_index=False)["Amount"].sum()
    )

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Spending by Category")

        fig = px.pie(
            category_data,
            names="Category",
            values="Amount",
            hole=0.4
        )

        st.plotly_chart(fig, width="stretch")

    with col2:
        st.subheader("Category-wise Expenses")

        fig = px.bar(
            category_data,
            x="Category",
            y="Amount",
            color="Category",
            text_auto=True
        )

        st.plotly_chart(fig, width="stretch")

else:
    st.info("Add expenses to view spending charts.")

st.divider()

# Smart Spending Insights
st.header("🧠 Smart Spending Insights")

if not monthly_df.empty:

    # Calculate category-wise monthly spending
    monthly_category = (
        monthly_df.groupby("Category", as_index=False)["Amount"]
        .sum()
        .sort_values("Amount", ascending=False)
    )

    # Calculate spending percentage
    monthly_category["Percentage"] = (
        monthly_category["Amount"] / monthly_expense
    ) * 100

    # Find highest spending category
    top_category = monthly_category.iloc[0]
    top_name = top_category["Category"]
    top_amount = top_category["Amount"]
    top_percentage = top_category["Percentage"]

    st.subheader("Your Spending Highlights")

    col1, col2 = st.columns(2)

    col1.metric(
        "Highest Spending Category",
        top_name
    )

    col2.metric(
        "Amount Spent in This Category",
        f"₹{top_amount:,.2f}"
    )

    st.write(
        f"Your highest spending is in **{top_name}**, "
        f"which accounts for **{top_percentage:.1f}%** "
        "of your monthly expenses."
    )

    st.subheader("Category-wise Spending Percentage")

    display_category = monthly_category.copy()
    display_category["Amount"] = display_category["Amount"].apply(
        lambda x: f"₹{x:,.2f}"
    )
    display_category["Percentage"] = (
        display_category["Percentage"].apply(
            lambda x: f"{x:.1f}%"
        )
    )

    st.dataframe(
        display_category,
        hide_index=True,
        width="stretch"
    )

    st.subheader("💡 Smart Suggestions")

    # Check monthly budget
    if current_budget > 0:
        if monthly_expense > current_budget:
            st.error(
                "You have exceeded your monthly budget. "
                "Try reducing non-essential expenses."
            )
        elif monthly_expense / current_budget >= 0.8:
            st.warning(
                "You have used 80% or more of your monthly budget. "
                "Be careful with your remaining spending."
            )
        else:
            st.success(
                "Your spending is currently within your monthly budget."
            )

    # Check category spending percentage
    if top_percentage > 40:
        st.warning(
            f"More than 40% of your spending is on {top_name}. "
            f"Consider reviewing your {top_name.lower()} expenses."
        )
    else:
        st.success(
            "Your spending is spread across different categories. "
            "Continue monitoring your expenses."
        )

    # Give category-specific suggestion
    suggestions = {
        "Food": "Try planning meals and reducing unnecessary food orders.",
        "Travel": "Consider public transport or sharing rides to reduce travel costs.",
        "Shopping": "Avoid unnecessary purchases and compare prices before buying.",
        "Education": "Plan your study-related purchases and look for affordable resources.",
        "Bills": "Monitor electricity, internet and other monthly bills.",
        "Health": "Plan healthcare expenses and keep track of regular costs.",
        "Other": "Review miscellaneous expenses and identify unnecessary spending."
    }

    st.info(
        f"**Suggestion for {top_name}:** "
        f"{suggestions.get(top_name, 'Review this category to find possible savings.')}"
    )

else:
    st.info(
        "Add expenses for this month to receive smart spending insights."
    )

st.divider()

# Expense History

# Expense History with Filters and Download
st.header("📋 Your Expense History")

if not df.empty:

    st.subheader("Filter Your Expenses")

    col1, col2 = st.columns(2)

    with col1:
        selected_categories = st.multiselect(
            "Select Categories",
            options=sorted(df["Category"].unique()),
            default=sorted(df["Category"].unique())
        )

    with col2:
        start_date = st.date_input(
            "Start Date",
            value=df["Date"].min().date()
        )

        end_date = st.date_input(
            "End Date",
            value=df["Date"].max().date()
        )

    if start_date > end_date:
        st.error("Start date cannot be after end date.")

    else:
        filtered_df = df[
            (df["Category"].isin(selected_categories)) &
            (df["Date"].dt.date >= start_date) &
            (df["Date"].dt.date <= end_date)
        ].copy()

        st.subheader("Filtered Expense Records")

        st.write(f"Number of records: {len(filtered_df)}")

        st.metric(
            "Filtered Total Expenses",
            f"₹{filtered_df['Amount'].sum():,.2f}"
        )

        display_df = filtered_df.copy()
        display_df["Date"] = display_df["Date"].dt.strftime("%Y-%m-%d")

        st.dataframe(
            display_df,
            width="stretch",
            hide_index=True
        )

        # Download filtered expenses
        csv_data = filtered_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="📥 Download Expenses as CSV",
            data=csv_data,
            file_name="my_expenses.csv",
            mime="text/csv"
        )

else:
    st.info("No expenses added yet.")
