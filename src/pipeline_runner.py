import os
from dotenv import load_dotenv
from api_simulator import FMCGStoreAPISimulator
from cloud_uploader import AWSDataLakeUploader

# Automatically look for the hidden .env file and load variables into runtime memory
load_dotenv()

# Extract variables securely from the operating system environment layers
AWS_ACCESS_KEY = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_BUCKET_NAME = os.getenv("AWS_BUCKET_NAME")

def execute_end_to_end_pipeline():
    print("==========================================================================")
    print("⚡ STARTING ENTERPRISE FMCG REAL-TIME SUPPLY CHAIN INGESTION PIPELINE ⚡")
    print("==========================================================================\n")
    
    # Validation check: Ensure the pipeline doesn't run if keys are missing from the .env
    if not all([AWS_ACCESS_KEY, AWS_SECRET_KEY, AWS_BUCKET_NAME]):
        print("❌ CRITICAL ERROR: Cloud credentials could not be loaded from environment.")
        print("Please verify your local configuration inside the hidden '.env' file.\n")
        return

    # Step 1: Initialize Simulated Production Data Ingestion Stream
    simulator = FMCGStoreAPISimulator(record_count=105000)
    df_catalog = simulator.fetch_live_inventory_catalog()
    df_sales = simulator.extract_transactional_stream()
    
    # Step 2: Establish Local Staging Target Directories
    raw_dir = os.path.join("data", "raw")
    os.makedirs(raw_dir, exist_ok=True)
    
    catalog_local_path = os.path.join(raw_dir, "supplier_catalog_master.csv")
    sales_local_path = os.path.join(raw_dir, "live_sales_stream.csv")
    
    df_catalog.to_csv(catalog_local_path, index=False)
    df_sales.to_csv(sales_local_path, index=False)
    print(f"💾 Checkpoint Saved: 105,000+ data payloads successfully staged at '{raw_dir}'\n")
    
    # Step 3: Initialize Cloud Architecture Client Connectors
    uploader = AWSDataLakeUploader(
        access_key=AWS_ACCESS_KEY,
        secret_key=AWS_SECRET_KEY,
        bucket_name=AWS_BUCKET_NAME
    )
    
    # Step 4: Automate Object Pushes straight to Amazon S3 Cloud
    print("📤 Commencing batch cloud synchronization sequence...")
    
    # Push Catalog Master Data
    uploader.upload_raw_landing_zone(
        local_file_path=catalog_local_path,
        s3_target_key="raw/supplier_catalog_master.csv"
    )
    
    # Push Sales Stream Transaction Logs
    uploader.upload_raw_landing_zone(
        local_file_path=sales_local_path,
        s3_target_key="raw/live_sales_stream.csv"
    )
    
    print("==========================================================================")
    print("✅ SUCCESS: DATA INGESTION PIPELINE FLUSHED TO CLOUD REPOSITORY")
    print("==========================================================================")

if __name__ == "__main__":
    execute_end_to_end_pipeline()