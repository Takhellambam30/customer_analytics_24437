import psycopg2
import pandas as pd
import json

# Database connection details
DB_NAME = "customer analytics"
DB_USER = "postgres"
DB_PASS = "30213"
DB_HOST = "localhost"
DB_PORT = "5432"

def get_db_connection():
    """Establishes and returns a database connection."""
    conn = psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASS,
        host=DB_HOST,
        port=DB_PORT
    )
    return conn

# Helper function to sanitize table and column names
def sanitize_name(name):
    """
    Sanitizes a string to be a valid PostgreSQL identifier.
    This is a simple implementation and might not cover all edge cases.
    """
    return ''.join(c for c in name if c.isalnum() or c == '_').lower()

# CRUD Operations
def create_table(table_name, columns):
    """
    Creates a new table in the database.
    
    Args:
        table_name (str): The name of the table to create.
        columns (dict): A dictionary mapping column names to data types.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    sanitized_table_name = sanitize_name(table_name)
    column_defs = ", ".join([f"{sanitize_name(col)} {data_type}" for col, data_type in columns.items()])
    
    query = f"""
    CREATE TABLE IF NOT EXISTS {sanitized_table_name} (
        id SERIAL PRIMARY KEY,
        {column_defs}
    );
    """
    
    try:
        cur.execute(query)
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cur.close()
        conn.close()

def insert_data(table_name, df):
    """
    Inserts data from a Pandas DataFrame into a specified table.
    
    Args:
        table_name (str): The name of the table to insert into.
        df (pd.DataFrame): The DataFrame containing the data.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    sanitized_table_name = sanitize_name(table_name)
    
    # Sanitize column names
    df.columns = [sanitize_name(col) for col in df.columns]
    
    columns = ", ".join(df.columns)
    placeholders = ", ".join(["%s"] * len(df.columns))
    
    query = f"INSERT INTO {sanitized_table_name} ({columns}) VALUES ({placeholders})"
    
    data_to_insert = [tuple(row) for row in df.itertuples(index=False)]
    
    try:
        cur.executemany(query, data_to_insert)
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cur.close()
        conn.close()

def get_data(table_name, filters=None):
    """
    Retrieves data from a specified table with optional filters.
    
    Args:
        table_name (str): The name of the table to read from.
        filters (dict): A dictionary of column-value pairs for filtering.
    
    Returns:
        list: A list of tuples containing the fetched data.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    sanitized_table_name = sanitize_name(table_name)
    
    query = f"SELECT * FROM {sanitized_table_name}"
    
    try:
        cur.execute(query)
        data = cur.fetchall()
        return data
    except Exception as e:
        raise e
    finally:
        cur.close()
        conn.close()

def update_data(table_name, record_id, column, new_value):
    """
    Updates a single record in a table.
    
    Args:
        table_name (str): The name of the table.
        record_id (int): The ID of the record to update.
        column (str): The column to update.
        new_value (any): The new value for the column.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    sanitized_table_name = sanitize_name(table_name)
    sanitized_column = sanitize_name(column)
    
    query = f"UPDATE {sanitized_table_name} SET {sanitized_column} = %s WHERE id = %s"
    
    try:
        cur.execute(query, (new_value, record_id))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cur.close()
        conn.close()

def delete_data(table_name, record_id):
    """
    Deletes a single record from a table.
    
    Args:
        table_name (str): The name of the table.
        record_id (int): The ID of the record to delete.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    sanitized_table_name = sanitize_name(table_name)
    
    query = f"DELETE FROM {sanitized_table_name} WHERE id = %s"
    
    try:
        cur.execute(query, (record_id,))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cur.close()
        conn.close()

def execute_query(query):
    """
    Executes a generic SQL query and returns the results.
    
    Args:
        query (str): The SQL query to execute.
    
    Returns:
        list: A list of tuples containing the fetched data.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute(query)
        # Check if the query returns a result set (e.g., SELECT)
        if cur.description:
            data = cur.fetchall()
            return data
        else:
            conn.commit()
            return None
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cur.close()
        conn.close()

# Key Metrics Calculation
def get_key_metrics():
    """
    Calculates example key metrics (LTV, CAC, Churn Rate).
    This is a simplified example. Real-world calculation would be more complex.
    
    Returns:
        dict: A dictionary of calculated metrics.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        # Example LTV calculation: Average Purchase Value * Purchase Frequency * Customer Lifespan
        # Assuming a simple model from a 'transactions' or 'orders' table
        cur.execute("SELECT AVG(sales), COUNT(id), COUNT(DISTINCT customer_id) FROM customers")
        result = cur.fetchone()
        
        # Placeholder values for demonstration
        avg_purchase_value = result[0] if result and result[0] else 50
        purchase_frequency = 2  # Avg purchases per year
        customer_lifespan = 3  # Avg years
        
        ltv = avg_purchase_value * purchase_frequency * customer_lifespan
        
        # Example CAC calculation: Total Marketing Spend / Number of New Customers
        # Placeholder values for demonstration
        total_marketing_spend = 50000
        new_customers = 1000
        cac = total_marketing_spend / new_customers if new_customers > 0 else 0
        
        # Example Churn Rate calculation: (Lost Customers / Total Customers at Start) * 100
        # Placeholder values for demonstration
        lost_customers = 50
        total_customers = result[1] if result and result[1] else 500
        churn_rate = (lost_customers / total_customers) * 100 if total_customers > 0 else 0
        
        return {
            "ltv": ltv,
            "cac": cac,
            "churn_rate": churn_rate
        }
    except Exception as e:
        print(f"Error calculating key metrics: {e}")
        return {"ltv": 0, "cac": 0, "churn_rate": 0}
    finally:
        cur.close()
        conn.close()
        
# Business Insights
def get_business_insights():
    """
    Provides business insights using COUNT, SUM, AVG, MIN, and MAX.
    
    Returns:
        dict: A dictionary of business insights.
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        query = """
        SELECT
            COUNT(*) AS total_customers,
            SUM(sales) AS total_sales,
            AVG(sales) AS avg_sales,
            MIN(sales) AS min_sales,
            MAX(sales) AS max_sales
        FROM customers;
        """
        cur.execute(query)
        result = cur.fetchone()
        
        if result:
            insights = {
                "total_customers": result[0],
                "total_sales": result[1],
                "avg_sales": result[2],
                "min_sales": result[3],
                "max_sales": result[4],
            }
            return insights
        else:
            return {}
    except Exception as e:
        print(f"Error retrieving business insights: {e}")
        return {}
    finally:
        cur.close()
        conn.close()

# User Management (Saving/Loading Configurations)
def save_dashboard_config(config_name, config_data):
    """
    Saves a dashboard configuration to a JSON file.
    
    Args:
        config_name (str): The name for the configuration.
        config_data (dict): The configuration data to save.
    """
    file_path = "dashboard_configs.json"
    try:
        with open(file_path, 'r') as f:
            configs = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        configs = {}
    
    configs[config_name] = config_data
    
    with open(file_path, 'w') as f:
        json.dump(configs, f, indent=4)

def load_dashboard_config():
    """
    Loads all saved dashboard configurations from a JSON file.
    
    Returns:
        dict: A dictionary of saved configurations.
    """
    file_path = "dashboard_configs.json"
    try:
        with open(file_path, 'r') as f:
            configs = json.load(f)
        return configs
    except (FileNotFoundError, json.JSONDecodeError):
        return {}