import pandas as pd
import numpy as np

class DataTransformer:
    """
    Handles all data cleaning and transformation logic using vectorized Pandas operations.
    Encapsulates logic to clean IDs, amounts, dates, and reconcile company information.
    """
    
    def __init__(self, df: pd.DataFrame):
        # We work on a copy to avoid SettingWithCopyWarning on the original DataFrame
        self.df = df.copy()

    def _clean_ids(self):
        """
        Ensures all records have a valid ID. Generates synthetic IDs for null values.
        """
        # Identify nulls or empty strings
        mask = self.df['id'].isna() | (self.df['id'] == '')
        
        if mask.any():
            # Generate generic IDs ('GEN_ID_0', 'GEN_ID_1'...) all at once
            count = mask.sum()
            self.df.loc[mask, 'id'] = [f'GEN_ID_{i}' for i in range(count)]
        
        # Enforce SQL limit: VARCHAR(24)
        self.df['id'] = self.df['id'].astype(str).str.slice(0, 24)

    def _clean_amounts(self):
        """
        Standardizes numerical amounts: handle nulls, enforce decimals, 
        take absolute values, and clip to database limits.
        """
        # Convert to numeric (coerce turns errors/strings into NaN)
        self.df['amount'] = pd.to_numeric(self.df['amount'], errors='coerce').fillna(0.0)
        
        # Absolute value
        self.df['amount'] = self.df['amount'].abs()
        
        # Round to 2 decimal places
        self.df['amount'] = self.df['amount'].round(2)

        # Enforce DECIMAL(16,2) max limit
        max_val = 99999999999999.99
        # .clip() replaces all values greater than max_val automatically
        self.df['amount'] = self.df['amount'].clip(upper=max_val)

    def _clean_dates(self):
        """
        Standardizes date formats using Pandas intelligent parsing.
        """
        # List of columns that contain timestamps
        date_cols = ['created_at', 'paid_at']

        for col in date_cols:
            if col in self.df.columns:
                # Invalid formats become NaT (Not a Time) instead of crashing
                self.df[col] = pd.to_datetime(self.df[col], errors='coerce')
                
                # If 'created_at' is missing, assume it happened NOW.
                if col == 'created_at':
                    self.df[col] = self.df[col].fillna(pd.Timestamp.now())

    def _clean_companies(self):
        """
        Reconciles missing Company IDs and Names without nested loops.
        Uses a hash map approach (dictionary mapping) for O(N) complexity.
        """
        # Create a "Master Record" of valid pairs
        # We only trust rows that have BOTH an ID and a Name to build our dictionary
        valid_map = self.df.dropna(subset=['company_id', 'name'])[['company_id', 'name']].drop_duplicates()
        
        # Create lookup dictionaries
        # If an ID maps to multiple names, this takes the last one found
        id_to_name = valid_map.set_index('company_id')['name'].to_dict()
        name_to_id = valid_map.set_index('name')['company_id'].to_dict()

        # Fill missing Company IDs using the Name
        mask_missing_id = self.df['company_id'].isna()
        self.df.loc[mask_missing_id, 'company_id'] = self.df.loc[mask_missing_id, 'name'].map(name_to_id)

        # Fill missing Names using the Company ID
        mask_missing_name = self.df['name'].isna()
        self.df.loc[mask_missing_name, 'name'] = self.df.loc[mask_missing_name, 'company_id'].map(id_to_name)

        # Handle orphans (Rows with neither ID nor Name match)
        # We rename 'name' to 'company_name' to match SQL schema later
        self.df['company_id'] = self.df['company_id'].fillna('UNKNOWN_COMP_ID').astype(str).str.slice(0, 24)
        self.df['company_name'] = self.df['name'].fillna('Unknown Company').astype(str).str.slice(0, 130)

    def process(self):
        """
        Orchestrates the cleaning pipeline and splits data into normalized tables.
        
        Returns:
            tuple: (df_companies, df_charges) ready for SQL ingestion.
        """
        # Execute cleaning steps sequentially
        self._clean_ids()

        # --- DEDUPLICATION STEP ---
        # Based on EDA findings: Remove duplicate IDs to prevent Primary Key violations in SQL.
        # We assume the bottom-most record in the file is the most recent version.
        self.df = self.df.drop_duplicates(subset=['id'], keep='last')

        self._clean_amounts()
        self._clean_dates()
        self._clean_companies()
        
        # Table 1: Companies
        # We select unique pairs of ID/Name. 
        df_companies = self.df[['company_id', 'company_name']].drop_duplicates(subset=['company_id']).copy()
        
        # Table 2: Charges
        # WE includes the foreign key 'company_id'. 
        df_charges = self.df[['id', 'company_id', 'amount', 'status', 'created_at', 'paid_at']].copy()
        
        return df_companies, df_charges