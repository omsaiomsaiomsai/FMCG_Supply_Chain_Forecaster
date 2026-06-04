# FMCG Supply Chain Analytics & Forecasting Pipeline

An end-to-end data engineering and analytics application that processes over 105,000 supply chain transactions to isolate procurement exposure, monitor financial capital lockup, and track supplier transit lag. 

The pipeline ingests raw logistics data, automates structural cleaning via Python, updates a relational staging environment in an Oracle Database, and deploys an interactive executive dashboard in Power BI.

---

## 🛠️ Tech Stack & Architecture

* **Data Layer:** Local Oracle Relational Database (SQL views, unique constraints)
* **Ingestion/ETL Pipeline:** Python (pandas, cx_Oracle / oracledb)
* **Data Visualization:** Power BI Desktop (Advanced DAX, DirectQuery data model)
* **Development Environment:** PyCharm / VS Code

---

## 📊 Dashboard Preview

![FMCG Supply Chain Executive Command Dashboard](FMCG_Supply_Chain_Dashboard_Preview.png)

The enterprise-grade analytical layout features 5 functional modules:
1. **Executive Capital & Operational Risk Command Header:** Tracks macro portfolio capital exposed and demand volatility.
2. **Fulfillment Domain Controller Slicer:** Offers interactive regional/sector filtering across 105K transactional records.
3. **Supply Chain Vulnerability Matrix (Scatter):** Segments suppliers by daily sales velocity against procurement lead times.
4. **Procurement Efficiency Chart (Combo Axis):** Direct comparison of capital holding blocks against supplier delay days.
5. **Granular Inventory Ledger (Matrix Grid):** Interactive product hierarchy drill-down utilizing context-aware alert logic.

---

## 🧠 Advanced Analytics & DAX Engineering

To prevent total summary bleeding and handle multi-level matrix visualization hierarchies gracefully, the application utilizes dynamic filter context mapping via `ISFILTERED`:

```dax
Capital_Lockup_Risk_Level = 
IF(
    ISFILTERED(Query1[PRODUCT_NAME]),
    IF(
        [Total_Capital_Lockup_INR] > 8000000, 
        "🔴 Extreme Lockup",
        IF(
            [Total_Capital_Lockup_INR] > 4000000, 
            "🟡 High Allocation", 
            "✅ Optimized"
        )
    ),
    IF(
        [Total_Capital_Lockup_INR] > 15000000, 
        "🚨 Critical Group Risk", 
        "🟢 Balanced Sector"
    )
)