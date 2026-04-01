"""Main game engine for the text adventure."""

from rooms import ROOMS, Room
from player import Player


class Game:
    """Main game class that handles the game loop and logic."""

    def __init__(self) -> None:
        self.player: Player | None = None
        self.running: bool = False

    def setup(self) -> None:
        """Initialize the game."""
        print("=" * 50)
        print("       WELCOME TO THE DUNGEON ESCAPE")
        print("=" * 50)
        print("\nCommands: go [direction], look, take [item],")
        print("          inventory, use [item], quit\n")

        name = input("Enter your character name: ").strip() or "Adventurer"
        self.player = Player(name, "entrance")
        self.running = True

    def look(self) -> None:
        """Display current room description."""
        if not self.player:
            return

        room = ROOMS[self.player.current_room]
        print(f"\n{'='*40}")
        print(f"Location: {room.name}")
        print(f"{'='*40}")
        print(room.description)

        # Show items in room
        if room.items:
            print(f"\nItems here: {', '.join(room.items)}")

        # Show available exits
        if room.exits:
            exits_str = ", ".join(room.exits.keys())
            print(f"Exits: {exits_str}")
        print()

    def go(self, direction: str) -> None:
        """Move in a direction."""
        if not self.player:
            return

        room = ROOMS[self.player.current_room]

        if direction not in room.exits:
            print(f"\nYou can't go {direction}.")
            return

        # Check if exit is locked
        if direction in room.locked_exits:
            required_item = room.locked_exits[direction]
            if self.player.has_item(required_item):
                print(f"\nYou use the {required_item} to unlock the door.")
                # Remove the lock after using key
                del room.locked_exits[direction]
            else:
                print(f"\nThe door is locked. You need a {required_item}.")
                return

        # Move to new room
        new_room_id = room.exits[direction]
        self.player.current_room = new_room_id

        # Check for victory
        if new_room_id == "victory":
            self.look()
            self.victory()
            return

        self.look()

    def take(self, item_name: str) -> None:
        """Take an item from the current room."""
        if not self.player:
            return

        room = ROOMS[self.player.current_room]

        # Find item (case-insensitive partial match)
        found_item = None
        for item in room.items:
            if item_name.lower() in item.lower():
                found_item = item
                break

        if found_item:
            room.items.remove(found_item)
            self.player.add_item(found_item)
        else:
            print(f"\nThere is no '{item_name}' here.")

    def use(self, item_name: str) -> None:
        """Use an item from inventory."""
        if not self.player:
            return

        # Find item in inventory
        found_item = None
        for item in self.player.inventory:
            if item_name.lower() in item.lower():
                found_item = item
                break

        if found_item:
            print(f"\nYou use the {found_item}.")
            if found_item == "torch":
                print("The torch casts flickering light around you.")
            elif found_item == "gem":
                print("The gem glows with a mysterious energy.")
            else:
                print("Nothing special happens.")
        else:
            print(f"\nYou don't have '{item_name}'.")

    def victory(self) -> None:
        """Handle victory condition."""
        if self.player:
            print(f"\nWell done, {self.player.name}!")
            print(f"You escaped with: {', '.join(self.player.inventory) or 'nothing'}")
        self.running = False

    def parse_command(self, command: str) -> None:
        """Parse and execute a player command."""
        if not command:
            return

        parts = command.lower().strip().split(maxsplit=1)
        action = parts[0]
        argument = parts[1] if len(parts) > 1 else ""

        match action:
            case "go" | "move" | "walk":
                if argument:
                    self.go(argument)
                else:
                    print("\nGo where? (north, south, east, west)")
            case "look" | "l":
                self.look()
            case "take" | "grab" | "pick":
                if argument:
                    self.take(argument)
                else:
                    print("\nTake what?")
            case "inventory" | "i" | "inv":
                if self.player:
                    self.player.show_inventory()
            case "use":
                if argument:
                    self.use(argument)
                else:
                    print("\nUse what?")
            case "quit" | "exit" | "q":
                print("\nThanks for playing!")
                self.running = False
            case "help" | "?":
                self.show_help()
            case _:
                print(f"\nUnknown command: '{action}'")
                print("Type 'help' for available commands.")

    def show_help(self) -> None:
        """Display help information."""
        print("\n" + "=" * 40)
        print("AVAILABLE COMMANDS")
        print("=" * 40)
        print("  go [direction]  - Move (north, south, east, west)")
        print("  look            - Look around the room")
        print("  take [item]     - Pick up an item")
        print("  use [item]      - Use an item from inventory")
        print("  inventory       - Show what you're carrying")
        print("  help            - Show this help message")
        print("  quit            - Exit the game")
        print("=" * 40 + "\n")

    def run(self) -> None:
        """Main game loop."""
        self.setup()
        self.look()

        while self.running:
            try:
                command = input("> ").strip()
                self.parse_command(command)
            except KeyboardInterrupt:
                print("\n\nGame interrupted.")
                break
            except EOFError:
                break

        print("\nGoodbye!")


if __name__ == "__main__":
    game = Game()
    game.run()
