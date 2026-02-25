# 📊 Data Pipeline Dashboard (NiFi + Airflow + PostgreSQL + Flask)

## 🚀 Project Overview

This project is an end-to-end data platform that ingests, processes, and analyzes financial transaction data.

It combines **Apache NiFi** for data ingestion and **Apache Airflow** for data transformation to build a complete analytics pipeline, with PostgreSQL as the data warehouse and Flask for dashboard visualization.

---

## 🏗️ Architecture

NiFi (Ingestion) → Raw Layer → Airflow (ETL) → Staging → Enriched → Data Mart → Dashboard

---

## ⚙️ Tech Stack

* **Apache NiFi** – Data ingestion (Raw layer)
* **Apache Airflow** – Workflow orchestration & ETL
* **PostgreSQL** – Data warehouse
* **Flask** – Dashboard / API (Coming Soon)
* **Docker** – Containerized environment
* **Python** – Data processing

---

## 📂 Data Pipeline

### 🔹 1. Data Ingestion (NiFi)

* Extracts raw data and loads into PostgreSQL
* Stores data in `raw` schema

---

### 🔹 2. Data Cleaning (Airflow)

* Removes invalid records
* Standardizes formats (dates, nulls)
* Outputs to `staging` schema

---

### 🔹 3. Data Enrichment

* Joins:

  * transactions
  * customers
  * products
* Produces `transactions_enriched`

---

### 🔹 4. Data Mart

Aggregated tables for analytics:

* `sales_summary`
* `customer_summary`
* `product_performance`
* `kpi_summary`

---

## 📊 Data Model Highlights

* Separates **Revenue**, **Refund**, and **Net Revenue**
* AOV calculated from valid (positive) transactions only
* Supports time-based analysis (monthly trends)
* Designed for BI tools and dashboards

---

## 📊 Dashboard (Coming Soon)

The dashboard will visualize:

* Sales performance (Revenue, Trends, Channels)
* Customer insights (New vs Returning, Top Customers)
* Product analytics (Top/Low performing products)

---

## ▶️ How to Run

```bash
docker compose up --build
```

Access:

* Airflow: http://localhost:8008
* (Dashboard coming soon)

---

## 📌 Key Features

* End-to-end pipeline from ingestion to analytics
* Separation of raw, staging, and mart layers
* Business-ready metrics (Revenue, Refund, AOV)
* Modular DAG design using Airflow

---

## 💡 Future Improvements

* Flask dashboard implementation
* Add real-time data ingestion
* Deploy to cloud (AWS/GCP)
* Add advanced KPIs (growth rate, retention)
