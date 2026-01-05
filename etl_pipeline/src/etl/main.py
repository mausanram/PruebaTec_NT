import pandas as pd
import sys
import os
from sqlalchemy import text


from src.etl.database import get_db_engine
from src.etl.transform import DataTransformer

def main():
    print("\n" + "="*50)
    print(" STARTING ETL PIPELINE ")
    print("="*50)

    # --- EXTRACTION LAYER ---
    # Smart path handling: works both locally and inside Docker
    input_file = './data/data_prueba_tecnica.csv' 
    if not os.path.exists(input_file):
        # Fallback for Docker container path
        input_file = '/app/data/data_prueba_tecnica.csv'

    print(f" Reading source file from: {input_file}")

    try:
        # Initialize Database Connection
        engine = get_db_engine()
        
        # Read Raw Data
        df_raw = pd.read_csv(input_file)
        print(f"Raw data loaded successfully: {df_raw.shape[0]} rows found.")

        # --- BRONZE LAYER: Staging ---
        # We save the raw data exactly as received
        print("Saving to Staging Table (Bronze Layer)...")
        df_raw.to_sql('staging_raw_transactions', engine, if_exists='replace', index=False)

    except Exception as e:
        print(f"CRITICAL ERROR during Extraction: {e}")
        sys.exit(1) # Exit with error code

    # --- TRANSFORMATION LAYER (Silver) ---
    print("\n Transforming data (Cleaning & Normalization)...")
    try:
        # Instantiate the transformer with raw data
        transformer = DataTransformer(df_raw)
        
        # Execute the pipeline (Cleaning -> Deduplication -> Normalization)
        df_companies, df_charges = transformer.process()
        
        print(f"----> Companies identified (Unique): {len(df_companies)}")
        print(f"----> Charges processed (Transactions): {len(df_charges)}")
    
    except Exception as e:
        print(f"CRITICAL ERROR during Transformation: {e}")
        sys.exit(1)

    # --- LOADING LAYER (Gold) ---
    print("\n Loading data to Database (Gold Layer)...")


    # If any step fails here, NOTHING is saved. This prevents corrupted states.
    try:
        with engine.begin() as conn:
            
            # Define Schema (DDL)
            # We create tables to enforce strict data types and constraints.
            print("----> 1/4: Enforcing SQL Schema...")
            conn.execute(text("""
                -- Master Table: Companies
                CREATE TABLE IF NOT EXISTS companies (
                    company_id VARCHAR(24) PRIMARY KEY,
                    company_name VARCHAR(130)
                );
                
                -- Transaction Table: Charges
                CREATE TABLE IF NOT EXISTS charges (
                    id VARCHAR(24) PRIMARY KEY,
                    company_id VARCHAR(24),
                    amount DECIMAL(16,2) NOT NULL,
                    status VARCHAR(30) NOT NULL,
                    created_at TIMESTAMP NOT NULL,
                    paid_at TIMESTAMP NULL,
                    -- Integrity Constraint: Ensure company_id exists in companies table
                    CONSTRAINT fk_company
                        FOREIGN KEY(company_id) 
                        REFERENCES companies(company_id)
                );
            """))

            # Truncate Tables (Clean Slate)
            print("----> 2/4: Cleaning old data (Truncate)...")
            conn.execute(text("TRUNCATE TABLE charges, companies RESTART IDENTITY CASCADE;"))

            # Insert Data
            print("----> 3/4: Batch Inserting Data...")
            
            # First insert companies to satisfy Foreign Key
            df_companies.to_sql('companies', conn, if_exists='append', index=False, method='multi', chunksize=1000)
            
            # Then insert charges
            df_charges.to_sql('charges', conn, if_exists='append', index=False, method='multi', chunksize=1000)

            # Create Reporting View
            print("----> 4/4: Creating Analytical View...")
            conn.execute(text("""
                CREATE OR REPLACE VIEW daily_company_charges AS
                SELECT 
                    DATE(c.created_at) as transaction_date,
                    comp.company_name,
                    SUM(c.amount) as total_amount,
                    COUNT(c.id) as transaction_count
                FROM charges AS c
                JOIN companies AS comp ON c.company_id = comp.company_id
                GROUP BY 1, 2
                ORDER BY 1 DESC, 3 DESC;
            """))

        print("\n" + "="*50)
        print(" ETL PIPELINE FINISHED SUCCESSFULLY ")
        print("="*50)

    except Exception as e:
        print(f"CRITICAL ERROR during Loading: {e}")
        # The 'with engine.begin()' block automatically rolled back changes here.
        sys.exit(1)

if __name__ == "__main__":
    main()