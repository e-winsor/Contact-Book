"""
Textual User Interface module for Contacts Book application.

Provides the terminal-based interface using Textual framework, including
the main application screen, dialog boxes, and user interaction handling.
"""

from textual.app import App, on
from textual.containers import Grid, Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Button, DataTable, Footer, Header, Input, Label, Static
import logging

logger = logging.getLogger(__name__)


class ContactsApp(App):
    """
    Main Textual application for contact management.

    Provides a terminal-based user interface with data table display,
    button panel, and dialog screens for contact operations.

    Attributes:
        db: Database instance for contact storage and retrieval
    """

    CSS_PATH = "./contacts.tcss"
    BINDINGS = [
        ("m", "toggle_dark_mode", "Toggle dark mode"),
        ("a", "add", "Add"),
        ("d", "delete", "Delete"),
        ("c", "clear_all", "Clear All"),
        ("q", "request_quit", "Quit"),
    ]

    def __init__(self, db):
        """
        Initialize the Contacts application with database connection.

        Args:
            db: Database instance for contact storage operations.
        """
        try:
            super().__init__()
            self.db = db
        except Exception as e:
            logger.error("Error initializing ContactsApp: %s", e)
            raise

    def compose(self):
        """
        Compose the application layout with widgets.

        Creates the main UI structure including:
        - Header with application title
        - Horizontal layout with contacts list and button panel
        - DataTable for displaying contacts
        - Vertical button panel with action buttons
        - Footer with key binding hints

        Returns:
            Generator yielding Textual widgets in composition order.

        Raises:
            Exception: If widget composition fails.
        """
        try:
            yield Header()
            contacts_list = DataTable(classes="contact-list")
            contacts_list.focus()
            contacts_list.add_columns("Name", "Phone", "Email")
            contacts_list.cursor_type = "row"
            contacts_list.zebra_stripes = True
            add_button = Button("Add", variant="success", id="add")
            add_button.focus()
            button_panel = Vertical(
                add_button,
                Button("Delete", variant="warning", id="delete"),
                Static(classes="separator"),
                Button("Clear All", variant="error", id="clear"),
                classes="button-panel",
            )
            yield Horizontal(contacts_list, button_panel)
            yield Footer()
        except Exception as e:
            logger.error("Error in compose method: %s", e)
            raise

    def on_mount(self):
        """
                Initialize application state after mounting.

        Sets application title, subtitle, and loads contacts from database.
        Called automatically by Textual when the application starts.

        Raises:
            Exception: If contact loading fails, shows error notification.
        """
        try:
            self.title = "Contacts"
            self.sub_title = "Contacts Book app with Textual and Python"
            self._load_contacts()
        except Exception as e:
            logger.error("Error in on_mount: %s", e)
            self.notify("Error loading contacts", severity="error")

    def _load_contacts(self):
        """
        Load contacts from database and populate the data table.

        Retrieves all contacts from the database and adds them to the
        DataTable widget for display. Handles database errors gracefully.

        Raises:
            Exception: If database access fails, shows error notification.
        """
        try:
            contacts_list = self.query_one(DataTable)
            for contact_data in self.db.get_all_contacts():
                id, *contact = contact_data
                contacts_list.add_row(*contact, key=id)
        except Exception as e:
            logger.error("Error loading contacts: %s", e)
            self.notify("Error loading contacts from database", severity="error")

    def action_toggle_dark_mode(self):
        """
        Toggle between dark and light color themes.

        Uses Textual's built-in dark mode toggle functionality.
        Bound to the 'm' key by default.
        """
        try:
            self.app.action_toggle_dark()
        except Exception as e:
            logger.error("Error toggling dark mode: %s", e)
            self.notify("Error toggling dark mode", severity="error")

    def action_request_quit(self):
        """
        Request application quit with confirmation dialog.

        Shows a QuestionDialog to confirm the user wants to quit the application.
        Only exits if the user confirms the action.

        Raises:
            Exception: If dialog creation fails, shows error notification.
        """
        try:

            def check_answer(accepted):
                if accepted:
                    self.exit()

            self.push_screen(QuestionDialog("Do you want to quit?"), check_answer)
        except Exception as e:
            logger.error("Error in quit request: %s", e)
            self.notify("Error handling quit request", severity="error")

    @on(Button.Pressed, "#add")
    def action_add(self):
        """
        Add a new contact via input dialog.

        Opens an InputDialog for user to enter contact details.
        Adds the contact to both database and UI table on confirmation.

        Raises:
            Exception: If dialog creation or contact addition fails.
        """
        try:

            def check_contact(contact_data):
                try:
                    if contact_data:
                        self.db.add_contact(contact_data)
                        id, *contact = self.db.get_last_contact()
                        self.query_one(DataTable).add_row(*contact, key=id)
                except Exception as e:
                    logger.error("Error adding contact: %s", e)
                    self.notify("Error adding contact to database", severity="error")

            self.push_screen(InputDialog(), check_contact)
        except Exception as e:
            logger.error("Error in add action: %s", e)
            self.notify("Error in opening add contact dialog", severity="error")

    @on(Button.Pressed, "#delete")
    def action_delete(self):
        """
        Delete the currently selected contact.

        Shows confirmation dialog before deleting the contact from both
        database and UI. Requires a contact to be selected.

        Raises:
            Exception: If deletion fails or no contact is selected.
        """
        try:
            contacts_list = self.query_one(DataTable)
            row_key, _ = contacts_list.coordinate_to_cell_key(
                contacts_list.cursor_coordinate
            )

            def check_answer(accepted):
                try:
                    if accepted and row_key:
                        self.db.delete_contact(id=row_key.value)
                        contacts_list.remove_row(row_key)
                except Exception as e:
                    logger.error("Error deleting contact: %s", e)
                    self.notify(
                        "Error deleting contact from database", severity="error"
                    )

            if not row_key:
                self.notify("No contact selected", severity="warning")

            name = contacts_list.get_row(row_key)[0]
            self.push_screen(
                QuestionDialog(f"Do you want to delete {name}'s contact?"),
                check_answer,
            )
        except Exception as e:
            logger.error("Error in delete action: %s", e)
            self.notify("Error during delete operation", severity="error")

    @on(Button.Pressed, "#clear")
    def action_clear_all(self):
        """
        Clear all contacts from the application.

        Shows a confirmation dialog before removing all contacts from
        both database and UI. This action cannot be undone.

        Raises:
            Exception: If clearance operation fails.
        """
        try:

            def check_answer(accepted):
                try:
                    if accepted:
                        self.db.clear_all_contacts()
                        self.query_one(DataTable).clear()
                except Exception as e:
                    logger.error("Error clearing all contacts: %s", e)
                    self.notify("Error clearing all contacts", severity="error")

            self.push_screen(
                QuestionDialog("Are you sure you want to remove all contacts?"),
                check_answer,
            )
        except Exception as e:
            logger.error("Error in clear all action: %s", e)
            self.notify("Error during clear all operation", severity="error")


class QuestionDialog(Screen):
    """
    Dialog screen for user confirmation actions.

    Used for confirming destructive operations like delete, clear all, and quit.
    Presents users with a yes/no choice for critical actions.

    Attributes:
        message: The confirmation message to display to the user.
    """

    def __init__(self, message, *args, **kwargs):
        """
        Initialize the question dialog with a message.

        Args:
            message: The confirmation question to display.
            *args: Variable length argument list.
            **kwargs: Arbitrary keyword arguments.
        """
        try:
            super().__init__(*args, **kwargs)
            self.message = message
        except Exception as e:
            logger.error("Error initializing QuestionDialog: %s", e)
            raise

    def compose(self):
        """
        Compose the question dialog layout.

        Creates a grid layout with the question message and yes/no buttons.
        The 'No' button is focused by default for safety.

        Returns:
            Generator yielding dialog widgets.

        Raises:
            Exception: If widget composition fails.
        """
        try:
            no_button = Button("No", variant="primary", id="no")
            no_button.focus()

            # Contains the widgets
            yield Grid(
                Label(self.message, id="question"),
                Button("Yes", variant="error", id="yes"),
                no_button,
                id="question-dialog",
            )
        except Exception as e:
            logger.error("Error in QuestionDialog compose: %s", e)
            raise

    def on_button_pressed(self, event):
        """
        Handle button press events in the dialog.

        Dismisses the dialog with True for 'Yes' button or False for 'No' button.
        Called automatically by Textual when buttons are pressed.

        Args:
            event: The button press event containing button ID information.
        """
        try:
            if event.button.id == "yes":
                self.dismiss(True)
            else:
                self.dismiss(False)
        except Exception as e:
            logger.error("Error in QuestionDialog button press: %s", e)
            self.dismiss(False)


class InputDialog(Screen):
    """
    Dialog screen for contact input and creation.

    Provides a form-like interface for users to enter contact information
    including name, phone number, and email address.
    """

    def compose(self):
        """
        Compose the contact input form layout.

        Creates a grid form with labels and input fields for:
        - Name (required)
        - Phone number (optional)
        - Email address (optional)

        Includes Cancel and OK buttons for form submission.

        Returns:
            Generator yielding form widgets.

        Raises:
            Exception: If widget composition fails.
        """
        try:
            yield Grid(
                Label("Add Contact", id="title"),
                Label("Name:", classes="label"),
                Input(
                    placeholder="Contact Name",
                    classes="input",
                    id="name",
                ),
                Label("Phone:", classes="label"),
                Input(
                    placeholder="Contact Phone",
                    classes="input",
                    id="phone",
                ),
                Label("Email:", classes="label"),
                Input(
                    placeholder="Contact Email",
                    classes="input",
                    id="email",
                ),
                Static(),
                Button("Cancel", variant="warning", id="cancel"),
                Button("Ok", variant="success", id="ok"),
                id="input-dialog",
            )
        except Exception as e:
            logger.error("Error in InputDialog compose: %s:", e)
            raise

    def on_button_pressed(self, event):
        """
        Handle form submission or cancellation.

        Processes the input data when OK is pressed or cancels the operation.
        Dismisses the dialog with contact data tuple or empty tuple on cancel.

        Args:
            event: The button press event containing button ID information.
        """
        try:
            if event.button.id == "ok":
                name = self.query_one("#name", Input).value
                phone = self.query_one("#phone", Input).value
                email = self.query_one("#email", Input).value
                self.dismiss((name, phone, email))
            else:
                self.dismiss(())
        except Exception as e:
            logger.error("Error in InputDialog button press: %s", e)
            self.dismiss(())
