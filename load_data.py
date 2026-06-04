import oracledb
import pandas as pd

try:
    # 1. Establish database connection
    connection = oracledb.connect(
        user="system",
        password="1234",
        dsn="localhost:1521/xe"
    )
    cursor = connection.cursor()
    print("🚀 Connected to local Oracle database successfully.")

    # 2. File paths
    supplier_file = r"C:\Users\amanz\Documents\FMCG_Supply_Chain_Forecaster\data\raw\supplier_catalog_master.csv"
    sales_file = r"C:\Users\amanz\Documents\FMCG_Supply_Chain_Forecaster\data\raw\live_sales_stream.csv"

    # 3. Clear existing database staging tables completely
    print("🧹 Clearing out database tables...")
    cursor.execute("DELETE FROM STG_LIVE_SALES_STREAM")
    cursor.execute("DELETE FROM STG_SUPPLIER_CATALOG")

    # 4. Import Supplier Master Data
    print("📋 Loading fresh supplier catalog rows...")
    df_supplier = pd.read_csv(supplier_file)
    df_supplier.columns = df_supplier.columns.str.strip().str.upper()
    
    # CRITICAL: Drop any duplicate Product IDs in the CSV file itself
    df_supplier = df_supplier.drop_duplicates(subset=['PRODUCT_ID'])
    
    for index, row in df_supplier.iterrows():
        cursor.execute("""
            INSERT INTO STG_SUPPLIER_CATALOG (PRODUCT_ID, PRODUCT_NAME, PRODUCT_CATEGORY, SUPPLIER_LEAD_TIME_DAYS, UNIT_COST_INR)
            VALUES (:1, :2, :3, :4, :5)
        """, (row['PRODUCT_ID'], row['PRODUCT_NAME'], row['PRODUCT_CATEGORY'], int(row['SUPPLIER_LEAD_TIME_DAYS']), float(row['UNIT_COST_INR'])))

    # 5. Import Live Sales Stream Data
    print("📊 Loading fresh sales stream transactions...")
    df_sales = pd.read_csv(sales_file)
    df_sales.columns = df_sales.columns.str.strip().str.upper()
    
    # CRITICAL: Drop any duplicate Transaction IDs in the CSV file itself
    df_sales = df_sales.drop_duplicates(subset=['TRANSACTION_ID'])
    
    for index, row in df_sales.iterrows():
        cursor.execute("""
            INSERT INTO STG_LIVE_SALES_STREAM (TRANSACTION_ID, TIMESTAMP_RAW, PRODUCT_ID, WAREHOUSE_ID, QUANTITY_DEMANDED, STORE_LOCATION)
            VALUES (:1, :2, :3, :4, :5, :6)
        """, (row['TRANSACTION_ID'], row['TIMESTAMP'], row['PRODUCT_ID'], row['WAREHOUSE_ID'], int(row['QUANTITY_DEMANDED']), row['STORE_LOCATION']))

    # 6. Commit changes permanently
    connection.commit()
    print("🎉 SUCCESS: All data rows are now physically locked into the database!")

except Exception as e:
    print(f"❌ DATABASE PIPELINE ERROR: {e}")

finally:
    if 'cursor' in locals() and cursor is not None: 
        cursor.close()
    if 'connection' in locals() and connection is not None: 
        connection.close()