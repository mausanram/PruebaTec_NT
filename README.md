# Data Engineering & Backend Technical Challenge

This repository contains a comprehensive, production-ready solution to the Technical Assessment. 
It demonstrates proficiency in **ETL Pipelines**, **Containerization (Docker)**, **Database Modeling**, and **Backend API Development**.

The project is structured as a **Monorepo** containing two distinct, isolated micro-services.

---

## Repository Structure

The solution is organized into two main modules to ensure separation of concerns:

```text
├── etl_pipeline/      # PART 1: Dockerized ETL Solution
│   ├── src/                  # Python Logic (Pandas, SQLAlchemy)
│   ├── data/                 # Raw source files (CSV)
│   ├── Dockerfile            # Container definition
│   └── docker-compose.yml    # Infrastructure Orchestration
│
└── api_service/       # PART 2: Algorithm & API Solution
    ├── app.py                # Flask Application & Core Logic
    └── requirements.txt      # API dependencies
```
## Part 1: Transaction Processing ETL

A fully containerized data pipeline that ingests raw transaction logs, normalizes the data, and loads it into a **PostgreSQL** database using a Star Schema approach.

### Key Features
* **Infrastructure as Code:** Fully containerized using Docker & Docker Compose.
* **Data Integrity:** Robust handling of missing values, timestamp standardization (ISO 8601), and schema enforcement.
* **Automated Analytics:** The pipeline automatically generates a SQL View (`daily_company_charges`) for immediate business insights.
* **Port Mapping:** Configured to run on port `5433` to avoid conflicts with local PostgreSQL instances.

### How to Run

**Prerequisites:** Docker installed.

1.  **Navigate to the ETL directory:**
    ```bash
    cd etl_pipeline
    ```

2.  **Create a `.env` file** in this folder with your database credentials:
    ```env
    DB_USER=postgres
    DB_PASSWORD=admin
    DB_NAME=transactions_db
    DB_PORT=5432
    DB_HOST=db
    ```

3.  **Build and Launch the Pipeline:**
    ```bash
    docker-compose up --build
    ```
    *Wait for the logs to show `ETL PIPELINE FINISHED SUCCESSFULLY`.*

4.  **Verify Results:**
    Connect to the database using any SQL client (e.g., DBeaver):
    * **Host:** `localhost`
    * **Port:** `5433` (External mapped port)
    * **User/Pass:** `postgres` / `admin`
    * **Database:** `transactions_db`

    Query the analytical view:
    ```sql
    SELECT * FROM daily_company_charges ORDER BY date DESC;
    ```
    Or just verify the views on the database.



## Part 2: Missing Number API

A hybrid Python application that solves the "Missing Number" algorithmic problem using **Set Theory** and **Gaussian Summation**. 
It functions as both a REST API and a CLI tool.

### Key Features
* **High Performance:** Uses Hash Maps (Sets) for **O(1)** lookup complexity instead of O(N) lists.
* **Mathematical Optimization:** Calculates the missing number using arithmetic series formulas.
* **Hybrid Execution:** Can be run as a Web Server (Flask) or a standalone Command Line Interface (CLI).
* **Clean Architecture:** Separation between Business Logic (`NumberSet` class) and Interface Layer (Flask).

### How to Run

**Prerequisites:** Python 3.9+

1.  **Navigate to the API directory:**
    ```bash
    cd api_service
    ```

2.  **Set up the environment:**
    ```bash
    python -m venv venv
    
    # Windows:
    .\venv\Scripts\activate
    
    # Linux/Mac:
    source venv/bin/activate
    
    pip install -r requirements.txt
    ```

3.  **Mode A: Run as CLI (Quick Test)**
    Extract a number and see the logic in action instantly:
    ```bash
    python app.py --extract 42
    ```

4.  **Mode B: Run as API Server**
    Start the server:
    ```bash
    python app.py --server
    ```
    
    **Test Endpoints:**
    * **Extract a number:**
        ```bash
        curl -X POST -H "Content-Type: application/json" -d '{"number": 42}' http://localhost:5000/extract
        ```
    * **Find missing number:**
        ```bash
        curl http://localhost:5000/missing
        ```

## Tech Stack

* **Languages:** Python 3.9
* **Data Engineering:** Pandas, SQLAlchemy, Psycopg2
* **Backend:** Flask, REST API
* **Infrastructure:** Docker, Docker Compose, PostgreSQL 15 (Alpine)
* **Tools:** Git, DBeaver

## Author: Mauricio Sánchez
