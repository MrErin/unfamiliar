"""Confirmation modal screen.

A reusable modal dialog for confirming actions.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from textual.containers import Container, Horizontal
from textual.screen import ModalScreen
from textual.widgets import Button, Label

if TYPE_CHECKING:
    from textual.app import ComposeResult
    from textual.events import Key


class ConfirmModal(ModalScreen[bool]):
    """Modal confirmation dialog.

    A themed confirmation dialog that blocks the parent screen
    until the user confirms or cancels.

    Attributes:
        message: The message to display in the dialog.
        confirm_label: The label for the confirm button.
    """

    DEFAULT_CSS = """
    ConfirmModal {
        align: center middle;
    }

    ConfirmModal > Container {
        background: $noir-bg-panel;
        border: solid $noir-border-accent;
        padding: 1 2;
        width: 60;
        height: auto;
    }

    ConfirmModal .dialog-message {
        color: $noir-text;
        margin-bottom: 1;
    }

    ConfirmModal .dialog-buttons {
        align: center middle;
        margin-top: 1;
    }

    ConfirmModal Button {
        margin: 0 1;
    }
    """

    def __init__(
        self,
        message: str,
        confirm_label: str = "Confirm",
    ) -> None:
        """Initialize the confirmation modal.

        Args:
            message: The message to display.
            confirm_label: Label for the confirm button.
        """
        super().__init__()
        self.message = message
        self.confirm_label = confirm_label

    def compose(self) -> ComposeResult:
        """Compose the modal layout."""
        with Container():
            yield Label(self.message, classes=["dialog-message"])
            with Horizontal(classes=["dialog-buttons"]):
                yield Button("Cancel", id="btn-cancel")
                yield Button(self.confirm_label, id="btn-confirm", variant="primary")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button press.

        Args:
            event: The button press event.
        """
        if event.button.id == "btn-confirm":
            self.dismiss(True)
        else:
            self.dismiss(False)

    def on_key(self, event: Key) -> None:
        """Handle key press.

        Args:
            event: The key event.
        """
        if event.key == "escape":
            self.dismiss(False)


__all__ = ["ConfirmModal"]
