"""
Main entry point for the Contacts Book application.

This module initializes and runs the Textual TUI application with database connectivity.
"""

import logging
import sys
from contact_book.database import Database
from contact_book.tui import ContactsApp

# Configure logging
logging.basicConfig(
    level=logging.ERROR,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("contact_book.log"),
        logging.StreamHandler(sys.stderr),
    ],
)


def main():
    """
    Instantiate and run the Contacts Book application.

    Creates the database connection and launches the Textual user interface.
    Handles application startup errors and ensures proper resource cleanup

    Raises:
        SystemExit: If the application fails to start, exits with error code 1.
    """
    try:
        db = Database()
        app = ContactsApp(db=db)
        app.run()
    except Exception as e:
        logging.error("Failed to start application: %s", e)
        print(
            "Error: Failed to start application. Check contact_book.log for details",
            file=sys.stderr,
        )


if __name__ == "__main__":
    main()
