import psycopg2
from psycopg2 import sql
import csv

DB_USER = "postgres"
DB_PASS = '2212o3'  
NEW_DB_NAME = "predictive_inventory"

def create_database_and_tables():
    # Connect to default 'postgres' db to create the NEW database

    conn = psycopg2.connect(host="localhost", user=DB_USER, password=DB_PASS, dbname="postgres")
    conn.autocommit = True
    cur = conn.cursor()

    try:
        # Check if database exists
        cur.execute(f"SELECT 1 FROM pg_catalog.pg_database WHERE datname = '{NEW_DB_NAME}'")
        exists = cur.fetchone()
        
        if not exists:
            print(f"Creating database '{NEW_DB_NAME}'...")
            cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(NEW_DB_NAME)))
        else:
            print(f"Database '{NEW_DB_NAME}' already exists.")
            
    finally:
        cur.close()
        conn.close()

    # Connect to the NEW database to create the table
    print("Connecting to new database to create table...")
    conn = psycopg2.connect(host="localhost", user=DB_USER, password=DB_PASS, dbname=NEW_DB_NAME)
    cur = conn.cursor()
    
    # Create the 'products' table structure
    cur.execute("""
        CREATE TABLE IF NOT EXISTS products (
            product_id SERIAL PRIMARY KEY,
            sku VARCHAR(50) UNIQUE NOT NULL,
            name VARCHAR(100) NOT NULL,
            category VARCHAR(50),
            unit_price DECIMAL(10, 2),
            holding_cost_annual DECIMAL(10, 2),
            lead_time_days INT
        );
    """)
    conn.commit()
    print("Table 'products' created successfully.")
    
    return conn  # Return connection 

def import_products_from_csv(conn, file_path):

    try:
        cur = conn.cursor()
        with open(file_path, 'r') as f:
            reader = csv.DictReader(f)
            
            count = 0
            for row in reader:
                cur.execute("""
                    INSERT INTO products (sku, name, category, unit_price, holding_cost_annual, lead_time_days)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (sku) DO NOTHING;
                """, (
                    row['sku'], 
                    row['name'], 
                    row['category'], 
                    float(row['unit_price']), 
                    float(row['holding_cost_annual']), 
                    int(row['lead_time_days'])
                ))
                count += 1
        
        conn.commit()
        print(f" Success! {count} products imported.")
    except FileNotFoundError:
        print(" Error: 'products.csv' file not found. Make sure it is in the same folder.")


if __name__ == "__main__":

    connection = create_database_and_tables()
    
    import_products_from_csv(connection, 'products.csv')
    

    connection.close()
