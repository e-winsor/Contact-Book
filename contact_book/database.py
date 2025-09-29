"""
Database module for Contact Book application

Handles all SQLite database operations including contact storage, retrieval
and management. Provides a clean interface for contact CRUD operations.
"""

import pathlib
import sqlite3
import logging

# Set up logging
logger = logging.getLogger(__name__)

DATABASE_PATH = pathlib.Path(__file__).parent / "contacts.db"


class Database:
    """
    SQLite database manager for contact storage and retrieval.

    Provides methods for all contact-related database operations including
    creating the database schema, adding, deleting, and querying contacts.

    Attributes:
        db: SQLite database connection object
        cursor: Database cursor for executing SQL queries
    """

    def __init__(self, db_path=DATABASE_PATH):
        """
        Initialize database connection and create contacts table.

        Args:
            db_path: Path to the SQL database file. Defaults to contacts.database
                in the package directory

        Raises:
            sqlite3.Error: If database connection or table creation fails.
            Exception: For any unexpected initialization errors.
        """
        try:
            self.db = sqlite3.connect(db_path)
            self.cursor = self.db.cursor()
            self._create_table()
        except sqlite3.Error as e:
            logger.error("Database connection error: %s", e)
            raise
        except Exception as e:
            logger.error("Unexpected error during database initialization: %s", e)
            raise

    def _create_table(self):
        """
        Create the contacts table if it doesn't exist.

        The table schema includes:
        - id: Primary key (auto-incrementing integer)
        - name: Contact name (text, required)
        - phone: Phone number (text, optional)
        - email: Email address (text, optional)

        Raises:
            sqlite3.Error: If table creation fails.
        """
        query = """
            CREATE TABLE IF NOT EXISTS contacts(
                id INTEGER PRIMARY KEY,
                name TEXT,
                phone TEXT,
                email TEXT
            );
        """
        try:
            self._run_query(query)
        except sqlite3.Error as e:
            logger.error("Table creation error: %s", e)
            raise

    def _run_query(self, query, *query_args):
        """
        Execute a SQL query with parameters and handle transactions.

        Args:
            query: SQL query string to execute
            *query_args: Variable length argument list for query parameters

        Returns:
            sqlite3.Cursor: The result cursor from the executed query

        Raises:
            sqlite3.Error: If query execution fails, rolls back transaction.
        """
        try:
            result = self.cursor.execute(query, [*query_args])
            self.db.commit()
            return result
        except sqlite3.Error as e:
            self.db.rollback()
            logger.error("Query execution error: %s, Query: %s", e, query)
            raise

    def get_all_contacts(self):
        """
        Retrieve all contacts from the database.

        Returns:
            list: List of tuples containing all contact records.
                  Each tuple contains (id, name, phone, email).
                  Returns empty list on error.
        """
        try:
            result = self._run_query("SELECT * FROM contacts;")
            return result.fetchall()
        except sqlite3.Error as e:
            logger.error("Error retrieving all contacts: %s", e)
            return []
        except Exception as e:
            logger.error("Unexpected error in get_all_contacts: %s", e)
            return []

    def get_last_contact(self):
        """
        Retrieve the most recently added contact.

        Returns:
            tuple: The last contact record as (id, name, phone, email).
                   Returns None if no contacts exist or on error.
        """
        try:
            result = self._run_query("SELECT * FROM contacts ORDER BY id DESC LIMIT 1;")
            return result.fetchone()
        except sqlite3.Error as e:
            logger.error("Error retrieving last contact: %s", e)
            return None
        except Exception as e:
            logger.error("Unexpected error in get_last_contact: %s", e)
            return None

    def add_contact(self, contact):
        """
        Add a new contact to the database.

        Args:
            contact: Tuple containing (name, phone, email) contact information.

        Raises:
            ValueError: If contact data is invalid (None or wrong length).
            sqlite3.Error: If database insertion fails.
            Exception: For any unexpected errors during insertion.
        """
        try:
            if not contact or len(contact) != 3:
                raise ValueError(
                    "Contact data must have exactly 3 fields (name, phone, email)"
                )

            self._run_query(
                "INSERT INTO contacts VALUES (NULL, ?, ?, ?);",
                *contact,
            )
        except sqlite3.Error as e:
            logger.error("Error adding contact: %s, Contact: %s", e, contact)
            raise
        except Exception as e:
            logger.error("Unexpected errror in add_contact: %s", e)
            raise

    def delete_contact(self, id):
        """
        Delete a contact from the database by ID.

        Args:
            id: The unique identifier of the contact to delete.

        Raises:
            ValueError: If contact ID is empty or None.
            sqlite3.Error: If database deletion fails.
            Exception: For any unexpected errors during deletion.
        """
        try:
            if not id:
                raise ValueError("Contact ID cannot be empty")

            self._run_query(
                "DELETE FROM contacts WHERE id=(?);",
                id,
            )
        except sqlite3.Error as e:
            logger.error("Error deleting contact: %s, ID: %s", e, id)
            raise
        except Exception as e:
            logger.error("Unexpected error in delete_contact: %s", e)
            raise

    def clear_all_contacts(self):
        """
        Remove all contacts from the database.

        Warning: This operation cannot be undone and will delete all contact records.

        Raises:
            sqlite3.Error: If database clearance fails.
            Exception: For any unexpected errors during clearance.
        """
        try:
            self._run_query("DELETE FROM contacts;")
        except sqlite3.Error as e:
            logger.error("Error clearing all contacts: %s", e)
            raise
        except Exception as e:
            logger.error("Unexpected error in clear_all_contacts: %s", e)
            raise

    def __del__(self):
        """
        Close database connection when the object is garbage collected.

        Ensures proper cleanup of database resources to prevent connection leaks.
        """
        try:
            if hasattr(self, "db"):
                self.db.close()
        except Exception as e:
            logger.error("Error closing database: %s", e)
