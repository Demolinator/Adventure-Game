"""Player module for the text adventure game."""


class Player:
    """Represents the player in the game."""

    def __init__(self, name: str, starting_room: str) -> None:
        self.name: str = name
        self.current_room: str = starting_room
        self.inventory: list[str] = []

    def add_item(self, item: str) -> None:
        """Add an item to inventory."""
        self.inventory.append(item)
        print(f"Picked up: {item}")

    def remove_item(self, item: str) -> bool:
        """Remove an item from inventory. Returns True if successful."""
        if item in self.inventory:
            self.inventory.remove(item)
            return True
        return False

    def has_item(self, item: str) -> bool:
        """Check if player has an item."""
        return item in self.inventory

    def show_inventory(self) -> None:
        """Display inventory contents."""
        if not self.inventory:
            print("Your inventory is empty.")
        else:
            print("\nInventory:")
            for item in self.inventory:
                print(f"  - {item}")
