"""Database operations module."""
import sqlite3
from typing import Optional, List, Dict, Any, Tuple
import logging
from contextlib import contextmanager
import json
from datetime import datetime
import streamlit as st
from .data_validator import DataValidator

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self, db_path: str):
        self.db_path = db_path
        
    @contextmanager
    def get_connection(self):
        """Context manager for database connections."""
        conn = None
        try:
            conn = sqlite3.connect(self.db_path)
            conn.execute("PRAGMA foreign_keys = ON")
            yield conn
        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
            raise
        finally:
            if conn:
                conn.close()
    
    def execute_query(self, query: str, params: tuple = None, fetch: bool = False) -> Optional[List]:
        """Execute a database query."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                    
                if fetch:
                    return cursor.fetchall()
                    
                conn.commit()
                return None
                
        except Exception as e:
            logger.error(f"Query execution error: {e}", exc_info=True)
            raise
    
    def execute_many(self, query: str, params: List[tuple]) -> bool:
        """Execute many database operations."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.executemany(query, params)
                conn.commit()
                return True
                
        except Exception as e:
            logger.error(f"Batch execution error: {e}", exc_info=True)
            raise

class CodeSitesManager:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
        # Get validator from session state
        self.validator = st.session_state.validator
    
    def create_table(self, table_name: str, data: List[Dict[str, str]]) -> bool:
        """Create a new code sites table and populate it."""
        try:
            # Drop existing table if it exists
            self.db.execute_query(f"DROP TABLE IF EXISTS {table_name}")
            
            # Create table with proper schema
            create_sql = f"""
                CREATE TABLE {table_name} (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    code TEXT UNIQUE NOT NULL,
                    address TEXT NOT NULL,
                    UNIQUE(code)
                )
            """
            self.db.execute_query(create_sql)
            
            # Insert data
            if data:
                self.insert_data(table_name, data)
            
            return True
            
        except Exception as e:
            logger.error(f"Error creating table {table_name}: {e}")
            raise
    
    def insert_data(self, table_name: str, data: List[Dict[str, str]]) -> bool:
        """Insert data into a code sites table."""
        try:
            # Ensure table exists with correct schema
            self.db.execute_query(f"""
                CREATE TABLE IF NOT EXISTS {table_name} (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    code TEXT UNIQUE NOT NULL,
                    address TEXT NOT NULL,
                    UNIQUE(code)
                )
            """)
            
            # Insert data
            values = [(item['code'], item['address']) for item in data]
            return self.db.execute_many(
                f"INSERT INTO {table_name} (code, address) VALUES (?, ?)",
                values
            )
        except Exception as e:
            logger.error(f"Error inserting data into {table_name}: {e}")
            raise
    
    def replace_data(self, table_name: str, data: List[Dict[str, str]]) -> bool:
        """Replace all data in a table."""
        try:
            # Start transaction
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                # Delete existing data
                cursor.execute(f"DELETE FROM {table_name}")
                # Insert new data
                values = [(item['code'], item['address']) for item in data]
                cursor.executemany(
                    f"INSERT INTO {table_name} (code, address) VALUES (?, ?)",
                    values
                )
                conn.commit()
            return True
        except Exception as e:
            logger.error(f"Error replacing data in {table_name}: {e}")
            raise
    
    def get_tables(self) -> List[str]:
        """Get list of available code sites tables."""
        result = self.db.execute_query(
            """
            SELECT name FROM sqlite_master 
            WHERE type='table' 
            AND name NOT IN (
                'sqlite_sequence',
                'office_addresses',
                'OfficeAddresses',
                'distances',
                'trips'
            )
            AND name != ''
            ORDER BY name
            """,
            fetch=True
        )
        return [row[0] for row in result] if result else []
    
    def get_sites(self, table_name: str) -> List[Dict]:
        """Get all sites from a table."""
        # Verify table exists and is a code sites table
        tables = self.get_tables()
        if table_name not in tables:
            raise ValueError(f"Table {table_name} is not a valid code sites table")

        rows = self.db.execute_query(
            f"""
            SELECT code, address
            FROM {table_name}
            ORDER BY code
            """,
            fetch=True
        )
        return [{'code': row[0], 'address': row[1]} for row in rows] if rows else []

    def delete_table(self, table_name: str) -> bool:
        """Delete a code sites table."""
        try:
            # Verify table exists and is a code sites table
            tables = self.get_tables()
            if table_name not in tables:
                raise ValueError(f"Table {table_name} is not a valid code sites table")

            self.db.execute_query(f"DROP TABLE IF EXISTS {table_name}")
            logger.info(f"Deleted table: {table_name}")
            return True
        except Exception as e:
            logger.error(f"Error deleting table {table_name}: {e}")
            raise

class OfficeAddressManager:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def save_address(self, name: str, address: str) -> bool:
        """Save or update an office address."""
        return self.db.execute_query(
            """
            INSERT INTO OfficeAddresses (name, address) 
            VALUES (?, ?) 
            ON CONFLICT(name) DO UPDATE SET address = excluded.address
            """,
            (name, address)
        ) is None
    
    def get_addresses(self) -> List[tuple]:
        """Get all saved office addresses."""
        return self.db.execute_query(
            "SELECT name, address FROM OfficeAddresses ORDER BY name",
            fetch=True
        ) or []

class TripManager:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def save_trips(self, data: Dict[str, Any]) -> bool:
        """Save generated trips."""
        return self.db.execute_query(
            """
            INSERT INTO trips 
            (consultant_name, report_month, target_kilometers, trips_data, office_address)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(consultant_name, report_month, target_kilometers, office_address)
            DO UPDATE SET trips_data = excluded.trips_data
            """,
            (
                data['consultant_name'],
                data['report_month'],
                data['target_kilometers'],
                json.dumps(data['trips_data']),
                data['office_address']
            )
        ) is None
    
    def get_trips(self, params: Dict[str, Any]) -> Optional[List[Dict]]:
        """Get saved trips."""
        result = self.db.execute_query(
            """
            SELECT trips_data
            FROM trips
            WHERE consultant_name = ?
            AND report_month = ?
            AND target_kilometers = ?
            AND office_address = ?
            """,
            (
                params['consultant_name'],
                params['report_month'],
                params['target_kilometers'],
                params['office_address']
            ),
            fetch=True
        )
        return json.loads(result[0][0]) if result else None 