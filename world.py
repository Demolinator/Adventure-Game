"""Game world definitions - rooms, enemies, and encounters."""

from dataclasses import dataclass, field
from typing import Optional
import random


@dataclass
class Enemy:
    """Enemy in the dungeon."""

    name: str
    hp: int
    max_hp: int
    damage: int
    xp_reward: int
    gold_reward: int
    description: str

    def is_alive(self) -> bool:
        return self.hp > 0

    def take_damage(self, damage: int) -> None:
        self.hp = max(0, self.hp - damage)


def create_goblin() -> Enemy:
    return Enemy(
        name="Goblin",
        hp=20,
        max_hp=20,
        damage=5,
        xp_reward=25,
        gold_reward=5,
        description="A small, green creature with sharp teeth."
    )


def create_skeleton() -> Enemy:
    return Enemy(
        name="Skeleton",
        hp=30,
        max_hp=30,
        damage=8,
        xp_reward=35,
        gold_reward=8,
        description="An animated skeleton clattering with malevolent energy."
    )


def create_orc() -> Enemy:
    return Enemy(
        name="Orc",
        hp=50,
        max_hp=50,
        damage=12,
        xp_reward=50,
        gold_reward=15,
        description="A brutish orc wielding a crude club."
    )


def create_dark_mage() -> Enemy:
    return Enemy(
        name="Dark Mage",
        hp=35,
        max_hp=35,
        damage=15,
        xp_reward=60,
        gold_reward=20,
        description="A robed figure channeling dark magic."
    )


def create_dungeon_master() -> Enemy:
    return Enemy(
        name="Dungeon Master",
        hp=100,
        max_hp=100,
        damage=20,
        xp_reward=200,
        gold_reward=100,
        description="The terrifying guardian of the dungeon's exit!"
    )


@dataclass
class Room:
    """A room in the dungeon."""

    id: str
    name: str
    description: str
    exits: dict[str, str] = field(default_factory=dict)
    items: list[str] = field(default_factory=list)
    enemy: Optional[Enemy] = None
    locked: bool = False
    requires_item: Optional[str] = None
    visited: bool = False
    shop: bool = False

    def to_dict(self) -> dict:
        """Convert room to dictionary."""
        data = {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "exits": self.exits,
            "items": self.items,
            "has_enemy": self.enemy is not None and self.enemy.hp > 0,
            "enemy_name": self.enemy.name if self.enemy and self.enemy.hp > 0 else None,
            "locked": self.locked,
            "shop": self.shop,
            "visited": self.visited,
        }
        return data


# The dungeon world
WORLD: dict[str, Room] = {
    "entrance": Room(
        id="entrance",
        name="Dungeon Entrance",
        description="You stand at the entrance of an ancient dungeon. Torches flicker on the damp stone walls. A staircase leads down into darkness.",
        exits={"down": "hallway"},
        items=["torch", "rusty_sword"],
    ),
    "hallway": Room(
        id="hallway",
        name="Dark Hallway",
        description="A long corridor stretches ahead. You hear dripping water echoing in the distance. To the east, you see a faint glow.",
        exits={"up": "entrance", "east": "goblin_cave", "west": "armory", "north": "intersection"},
        enemy=None,  # Random encounter chance
    ),
    "goblin_cave": Room(
        id="goblin_cave",
        name="Goblin Cave",
        description="A small cave with bones scattered on the floor. The goblin who lives here doesn't look happy to see you!",
        exits={"west": "hallway"},
        enemy=create_goblin(),
        items=["coin", "coin", "health_potion"],
    ),
    "armory": Room(
        id="armory",
        name="Abandoned Armory",
        description="Old weapon racks line the walls. Most weapons have rusted away, but some gear remains salvageable.",
        exits={"east": "hallway"},
        items=["leather_armor", "iron_sword"],
    ),
    "intersection": Room(
        id="intersection",
        name="Four-Way Intersection",
        description="Tunnels branch off in multiple directions. You can hear faint chanting from the north.",
        exits={"south": "hallway", "north": "ritual_room", "east": "treasury", "west": "merchant"},
    ),
    "merchant": Room(
        id="merchant",
        name="Merchant's Corner",
        description="A shady merchant has set up shop here. 'Got wares if you got coin!' he cackles.",
        exits={"east": "intersection"},
        shop=True,
    ),
    "treasury": Room(
        id="treasury",
        name="Treasury",
        description="Gold coins are scattered across the floor, but a skeleton stands guard!",
        exits={"west": "intersection"},
        enemy=create_skeleton(),
        items=["gem", "coin", "coin", "coin", "chainmail"],
    ),
    "ritual_room": Room(
        id="ritual_room",
        name="Dark Ritual Chamber",
        description="An orc shaman performs a dark ritual. He spots you and roars in anger!",
        exits={"south": "intersection", "north": "boss_chamber"},
        enemy=create_orc(),
        items=["magic_staff", "mana_potion"],
    ),
    "boss_chamber": Room(
        id="boss_chamber",
        name="Final Chamber",
        description="A massive iron door stands before you. The Dungeon Master awaits!",
        exits={"south": "ritual_room", "north": "freedom"},
        enemy=create_dungeon_master(),
        locked=True,
        requires_item="key",
    ),
    "freedom": Room(
        id="freedom",
        name="Freedom",
        description="You step through the door into bright sunlight. Congratulations, you've escaped the dungeon!",
        exits={},
    ),
}

# Shop inventory
SHOP_ITEMS = [
    {"id": "health_potion", "name": "Health Potion", "price": 10, "heal": 25},
    {"id": "mana_potion", "name": "Mana Potion", "price": 10, "restore": 15},
    {"id": "iron_sword", "name": "Iron Sword", "price": 25, "damage": 10, "slot": "weapon"},
    {"id": "chainmail", "name": "Chainmail", "price": 35, "defense": 7, "slot": "armor"},
]


def get_random_encounter() -> Optional[Enemy]:
    """Chance for random enemy encounter."""
    if random.random() < 0.2:  # 20% chance
        encounters = [create_goblin, create_skeleton, create_orc]
        return random.choice(encounters)()
    return None


def reset_world() -> None:
    """Reset world state (for new games)."""
    for room in WORLD.values():
        room.visited = False
        room.enemy = None
        room.items = []

    # Restore initial items and enemies
    WORLD["entrance"].items = ["torch", "rusty_sword"]
    WORLD["goblin_cave"].items = ["coin", "coin", "health_potion"]
    WORLD["goblin_cave"].enemy = create_goblin()
    WORLD["armory"].items = ["leather_armor", "iron_sword"]
    WORLD["treasury"].items = ["gem", "coin", "coin", "coin", "chainmail"]
    WORLD["treasury"].enemy = create_skeleton()
    WORLD["ritual_room"].items = ["magic_staff", "mana_potion"]
    WORLD["ritual_room"].enemy = create_orc()
    WORLD["boss_chamber"].enemy = create_dungeon_master()
    WORLD["boss_chamber"].locked = True
