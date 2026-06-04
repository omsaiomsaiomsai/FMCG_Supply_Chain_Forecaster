import datetime
import os
import random
import pandas as pd
from faker import Faker

# Initialize Faker for generating realistic corporate metadata
fake = Faker()


class FMCGStoreAPISimulator:
    """Simulates real-time enterprise REST API endpoints providing transactional sales

    and supplier inventory logs for an FMCG Supply Chain network.
    """

    def __init__(self, record_count=105000):
        self.record_count = record_count
        # Static portfolio of products in an FMCG distribution grid
        self.product_portfolio = {
            "PROD001": {"name": "Premium Basmati Rice 5kg", "category": "Grains"},
            "PROD002": {"name": "Refined Sunflower Oil 1L", "category": "Oils"},
            "PROD003": {"name": "Organic Whole Wheat Atta 10kg", "category": "Flour"},
            "PROD004": {"name": "Instant Masala Noodles 4-Pack", "category": "Packaged Food"},
            "PROD005": {"name": "Double-Refined Sugar 1kg", "category": "Sweeteners"},
            "PROD006": {"name": "Iodized Table Salt 1kg", "category": "Sweeteners"},
            "PROD007": {"name": "Herbal Tea Bags 100pc", "category": "Beverages"},
            "PROD008": {"name": "Anti-Bacterial Handwash 500ml", "category": "Personal Care"},
            "PROD009": {"name": "Citrus Dishwashing Liquid 750ml", "category": "Household"},
            "PROD010": {"name": "Multi-Surface Floor Cleaner 1L", "category": "Household"},
        }
        # Active warehouse nodes
        self.warehouses = ["WH-MUMBAI-01", "WH-THANE-02", "WH-NAVI-MUMBAI-03"]

    def fetch_live_inventory_catalog(self):
        """Simulates calling GET /api/v1/warehouse/catalog to fetch production master records."""
        catalog_data = []
        for p_id, info in self.product_portfolio.items():
            catalog_data.append(
                {
                    "Product_ID": p_id,
                    "Product_Name": info["name"],
                    "Product_Category": info["category"],
                    "Supplier_Lead_Time_Days": random.choice([2, 3, 4, 5, 7]),
                    "Unit_Cost_INR": round(random.uniform(30.0, 450.0), 2),
                }
            )
        return pd.DataFrame(catalog_data)

    def extract_transactional_stream(self):
        """Simulates streaming active POS data entries via paginated transaction API endpoints."""
        start_date = datetime.date(2026, 1, 1)
        transactions = []

        print(
            f"🚀 Initiating data stream extraction logic: Simulating {self.record_count} inventory transactions..."
        )

        for _ in range(self.record_count):
            product_id = random.choice(list(self.product_portfolio.keys()))
            units_sold = random.randint(5, 120)  # Typical FMCG wholesale order size
            random_days = random.randint(0, 150)  # Covers a multi-month period in 2026
            transaction_date = start_date + datetime.timedelta(days=random_days)

            transactions.append(
                {
                    "Transaction_ID": f"TXN{random.randint(10000000, 99999999)}",
                    "Timestamp": datetime.datetime.combine(
                        transaction_date,
                        datetime.time(
                            random.randint(0, 23), random.randint(0, 59), random.randint(0, 59)
                        ),
                    ).strftime("%Y-%m-%d %H:%M:%S"),
                    "Product_ID": product_id,
                    "Warehouse_ID": random.choice(self.warehouses),
                    "Quantity_Demanded": units_sold,
                    "Store_Location": fake.city() + " Hub",
                }
            )

        return pd.DataFrame(transactions)


if __name__ == "__main__":
    # Local integration test execution to verify pipeline compilation
    simulator = FMCGStoreAPISimulator(record_count=105000)

    # Execute simulation extractions
    df_catalog = simulator.fetch_live_inventory_catalog()
    df_sales = simulator.extract_transactional_stream()

    # Define target path routing targets
    raw_dir = os.path.join("data", "raw")

    # Write objects locally to disk simulating landing staging files
    df_catalog.to_csv(os.path.join(raw_dir, "supplier_catalog_master.csv"), index=False)
    df_sales.to_csv(os.path.join(raw_dir, "live_sales_stream.csv"), index=False)

    print(f"✅ Extraction Pipeline Complete! Data staging initialized inside: {raw_dir}")