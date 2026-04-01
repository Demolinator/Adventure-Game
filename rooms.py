"""Room definitions for the text adventure game."""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Room:
    """Represents a room in the game world."""

    name: str
    description: str
    exits: dict[str, str] = field(default_factory=dict)
    items: list[str] = field(default_factory=list)
    locked_exits: dict[str, str] = field(default_factory=dict)
    required_item: Optional[str] = None


# Define the game world
ROOMS: dict[str, Room] = {
    "entrance": Room(
        name="Dungeon Entrance",
        description="You stand at the entrance of an ancient dungeon.\n"
        "Torches flicker on the damp stone walls.",
        exits={"north": "hallway"},
        items=["torch"],
    ),
    "hallway": Room(
        name="Dark Hallway",
        description="A long corridor stretches ahead.\n"
        "You hear dripping water echoing in the distance.",
        exits={"south": "entrance", "east": "chest_room", "north": "locked_door"},
        items=["coin"],
    ),
    "chest_room": Room(
        name="Treasure Chamber",
        description="A small room with ornate decorations.",
        exits={"west": "hallway"},
        items=["key", "gem"],
    ),
    "locked_door": Room(
        name="Mysterious Door",
        description="A massive iron door blocks your path.\n"
        "It has a keyhole shaped like an ancient symbol.",
        exits={"south": "hallway", "north": "victory"},
        locked_exits={"north": "key"},
    ),
    "victory": Room(
        name="Freedom",
        description="You step through the door into bright sunlight.\n"
        "Congratulations! You have escaped the dungeon!",
        exits={},
    ),
}
