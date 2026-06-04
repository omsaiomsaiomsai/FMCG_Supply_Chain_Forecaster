-- ==========================================================================
-- ENTERPRISE FMCG SUPPLY CHAIN DATA WAREHOUSE SCHEMA & ANALYTICS PIPELINE
-- ==========================================================================

-- STEP 1: WAREHOUSE STAGING LAYER
-- Creates the core target tables for incremental or batch data warehouse insertion.

CREATE TABLE STG_SUPPLIER_CATALOG (
    Product_ID VARCHAR2(20) PRIMARY KEY,
    Product_Name VARCHAR2(100),
    Product_Category VARCHAR2(50),
    Supplier_Lead_Time_Days NUMBER(5),
    Unit_Cost_INR NUMBER(10, 2)
);

CREATE TABLE STG_LIVE_SALES_STREAM (
    Transaction_ID VARCHAR2(20) PRIMARY KEY,
    Timestamp_Raw VARCHAR2(30),
    Product_ID VARCHAR2(20),
    Warehouse_ID VARCHAR2(30),
    Quantity_Demanded NUMBER(10),
    Store_Location VARCHAR2(100)
);

-- --------------------------------------------------------------------------
-- STEP 2: ADVANCED PREDICTIVE INVENTORY FORECASTING VIEW
-- This script utilizes window functions and aggregations to calculate core supply 
-- chain metrics: Safety Stock, Lead Time Demand, and the optimal Reorder Point (ROP).
-- --------------------------------------------------------------------------

CREATE OR REPLACE VIEW V_EXECUTIVE_INVENTORY_FORECAST AS
WITH ProductDailySales AS (
    -- Section A: Aggregates total sales by product per day to isolate historical demand variations
    SELECT 
        Product_ID,
        TRUNC(TO_DATE(Timestamp_Raw, 'YYYY-MM-DD HH24:MI:SS')) AS Sales_Date,
        SUM(Quantity_Demanded) AS Total_Daily_Units_Sold
    FROM 
        STG_LIVE_SALES_STREAM
    GROUP BY 
        Product_ID, 
        TRUNC(TO_DATE(Timestamp_Raw, 'YYYY-MM-DD HH24:MI:SS'))
),
InventoryMetrics AS (
    -- Section B: Evaluates average daily burn rates alongside historical peak volatility spikes
    SELECT 
        Product_ID,
        ROUND(AVG(Total_Daily_Units_Sold), 2) AS Avg_Daily_Sales,
        MAX(Total_Daily_Units_Sold) AS Max_Daily_Sales
    FROM 
        ProductDailySales
    GROUP BY 
        Product_ID
)
-- Section C: Joins production metrics against lead-time frames to determine systemic reorder thresholds
SELECT 
    c.Product_ID,
    c.Product_Name,
    c.Product_Category,
    c.Supplier_Lead_Time_Days,
    c.Unit_Cost_INR,
    m.Avg_Daily_Sales,
    m.Max_Daily_Sales,
    
    -- Formula: Safety Stock = (Max Daily Sales * Max Lead Time) - (Avg Daily Sales * Avg Lead Time)
    -- Ensures the distribution hub has stock buffers during unexpected seasonal spikes
    ROUND((m.Max_Daily_Sales * c.Supplier_Lead_Time_Days) - (m.Avg_Daily_Sales * c.Supplier_Lead_Time_Days), 0) AS Safety_Stock_Units,
    
    -- Formula: Reorder Point (ROP) = (Avg Daily Sales * Lead Time) + Safety Stock
    -- The absolute threshold triggering proactive distribution inventory routing alerts
    ROUND((m.Avg_Daily_Sales * c.Supplier_Lead_Time_Days) + 
          ((m.Max_Daily_Sales * c.Supplier_Lead_Time_Days) - (m.Avg_Daily_Sales * c.Supplier_Lead_Time_Days)), 0) AS Reorder_Point_Threshold
FROM 
    STG_SUPPLIER_CATALOG c
JOIN 
    InventoryMetrics m ON c.Product_ID = m.Product_ID;

-- --------------------------------------------------------------------------
-- STEP 3: HIGH-PRIORITY STOCKOUT EXPOSURE AUDIT
-- Generates actionable operational flags for items whose stock profiles cross safety margins.
-- --------------------------------------------------------------------------
SELECT 
    Product_ID,
    Product_Name,
    Product_Category,
    Reorder_Point_Threshold,
    Safety_Stock_Units,
    ROUND(Reorder_Point_Threshold * Unit_Cost_INR, 2) AS Capital_Lockup_At_Reorder
FROM 
    V_EXECUTIVE_INVENTORY_FORECAST
WHERE 
    Reorder_Point_Threshold > 500
ORDER BY 
    Capital_Lockup_At_Reorder DESC;