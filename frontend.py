import streamlit as st
import pandas as pd
from backend import (
    create_table,
    insert_data,
    get_data,
    get_key_metrics,
    get_business_insights,
    update_data,
    delete_data,
    execute_query,
    save_dashboard_config,
    load_dashboard_config
)

# Set page title and layout
st.set_page_config(page_title="Customer Analytics Dashboard", layout="wide")
st.title("Customer Analytics Dashboard 📊")
st.markdown("---")

def data_ingestion_section():
    st.header("1. Data Ingestion")
    st.markdown("---")
    st.subheader("Upload CSV File")
    uploaded_file = st.file_uploader("Choose a CSV file", type="csv")
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            st.write("File uploaded successfully! Preview of the data:")
            st.dataframe(df)

            st.subheader("Define Table Schema")
            table_name = st.text_input("Enter a table name")
            if table_name:
                st.write("Please review and confirm the schema before ingestion.")
                columns = {}
                for col in df.columns:
                    data_type = st.selectbox(f"Data type for `{col}`", ["TEXT", "INTEGER", "FLOAT", "DATE"], key=col)
                    columns[col] = data_type
                
                if st.button("Ingest Data"):
                    # Create a table and insert data
                    create_table(table_name, columns)
                    insert_data(table_name, df)
                    st.success(f"Data ingested and table `{table_name}` created successfully!")
        except Exception as e:
            st.error(f"An error occurred during file ingestion: {e}")

def data_analysis_section():
    st.header("2. Data Analysis & Metrics")
    st.markdown("---")
    st.subheader("Calculate Key Metrics")
    metric_options = ["Customer Lifetime Value (LTV)", "Customer Acquisition Cost (CAC)", "Churn Rate"]
    selected_metrics = st.multiselect("Select metrics to calculate", metric_options)
    
    if st.button("Calculate Metrics"):
        st.write("Calculating selected metrics...")
        metrics = get_key_metrics()
        for metric in selected_metrics:
            if metric == "Customer Lifetime Value (LTV)":
                st.info(f"Customer Lifetime Value (LTV): ${metrics['ltv']:.2f}")
            elif metric == "Customer Acquisition Cost (CAC)":
                st.info(f"Customer Acquisition Cost (CAC): ${metrics['cac']:.2f}")
            elif metric == "Churn Rate":
                st.info(f"Churn Rate: {metrics['churn_rate']:.2f}%")
    st.markdown("---")
    st.subheader("Apply Filters and Aggregations")
    st.text_input("Enter a custom SQL query to filter and aggregate data (e.g., SELECT region, SUM(sales) FROM customers GROUP BY region)")
    # This is a placeholder for a more advanced query builder.
    if st.button("Run Query"):
        st.warning("Feature under development.")

def dashboard_section():
    st.header("3. Dashboard and Visualization")
    st.markdown("---")
    
    # Example visualization
    st.subheader("Example Visualizations")
    st.write("Below is an example of a simple visualization based on the `customers` table.")
    
    try:
        data = get_data("customers")
        if data:
            df = pd.DataFrame(data, columns=["id", "name", "email", "region", "sales", "status"])
            
            st.subheader("Sales by Region")
            sales_by_region = df.groupby('region')['sales'].sum()
            st.bar_chart(sales_by_region)
            
            st.subheader("Customer Status Distribution")
            customer_status = df['status'].value_counts()
            st.pie_chart(customer_status)
    except Exception as e:
        st.warning(f"Could not load example visualizations. Please ensure a `customers` table exists with `region`, `sales`, and `status` columns. Error: {e}")
        
    st.markdown("---")
    st.subheader("Save/Load Dashboard Configurations")
    config_name = st.text_input("Enter a name for your dashboard configuration")
    if st.button("Save Configuration"):
        save_dashboard_config(config_name, {"charts": ["sales_by_region", "customer_status"]})
        st.success(f"Dashboard configuration '{config_name}' saved.")
    
    load_config_name = st.selectbox("Select a configuration to load", ["-"] + list(load_dashboard_config().keys()))
    if load_config_name != "-":
        config = load_dashboard_config().get(load_config_name)
        st.write(f"Loaded configuration for '{load_config_name}': {config}")

def crud_operations_section():
    st.header("4. CRUD Operations")
    st.markdown("---")
    st.subheader("Data Management (CRUD)")
    operation = st.selectbox("Select CRUD Operation", ["Read", "Create", "Update", "Delete"])

    if operation == "Read":
        table_name = st.text_input("Enter table name to read data from", "customers")
        if st.button("Read Data"):
            data = get_data(table_name)
            if data:
                st.dataframe(pd.DataFrame(data))
            else:
                st.info("No data found or table does not exist.")
    
    elif operation == "Create":
        st.write("This is handled in the Data Ingestion section.")
        st.info("Please use the 'Data Ingestion' section to upload a CSV and create a table.")

    elif operation == "Update":
        table_name = st.text_input("Enter table name to update data in", "customers")
        st.write("Update a record by ID")
        record_id = st.text_input("Enter the ID of the record to update")
        column_to_update = st.text_input("Enter the column name to update")
        new_value = st.text_input("Enter the new value")
        
        if st.button("Update Record"):
            try:
                if record_id and column_to_update and new_value:
                    update_data(table_name, int(record_id), column_to_update, new_value)
                    st.success("Record updated successfully!")
                else:
                    st.warning("Please fill in all fields.")
            except Exception as e:
                st.error(f"Error updating record: {e}")

    elif operation == "Delete":
        table_name = st.text_input("Enter table name to delete data from", "customers")
        st.write("Delete a record by ID")
        record_id = st.text_input("Enter the ID of the record to delete")
        if st.button("Delete Record"):
            try:
                if record_id:
                    delete_data(table_name, int(record_id))
                    st.success("Record deleted successfully!")
                else:
                    st.warning("Please enter a valid ID.")
            except Exception as e:
                st.error(f"Error deleting record: {e}")

def business_insights_section():
    st.header("5. Business Insights")
    st.markdown("---")
    st.subheader("Summary Statistics from the `customers` table")
    try:
        insights = get_business_insights()
        if insights:
            st.metric(label="Total Customers (COUNT)", value=insights.get('total_customers', 'N/A'))
            st.metric(label="Total Sales (SUM)", value=f"${insights.get('total_sales', 0):.2f}")
            st.metric(label="Average Sales per Customer (AVG)", value=f"${insights.get('avg_sales', 0):.2f}")
            st.metric(label="Minimum Sales (MIN)", value=f"${insights.get('min_sales', 0):.2f}")
            st.metric(label="Maximum Sales (MAX)", value=f"${insights.get('max_sales', 0):.2f}")
        else:
            st.info("No business insights available. Please ensure the `customers` table exists with `sales` and other relevant columns.")
    except Exception as e:
        st.error(f"Could not retrieve business insights. Error: {e}")

# Main App Layout
with st.sidebar:
    st.header("Navigation")
    st.markdown("---")
    page = st.radio("Go to", ["Data Ingestion", "Data Analysis", "Dashboard", "CRUD Operations", "Business Insights"])

if page == "Data Ingestion":
    data_ingestion_section()
elif page == "Data Analysis":
    data_analysis_section()
elif page == "Dashboard":
    dashboard_section()
elif page == "CRUD Operations":
    crud_operations_section()
elif page == "Business Insights":
    business_insights_section()