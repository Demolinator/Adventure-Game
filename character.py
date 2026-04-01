"""Character system for the web adventure game."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class CharacterClass(Enum):
    WARRIOR = "warrior"
    MAGE = "mage"
    ROGUE = "rogue"


@dataclass
class CharacterStats:
    """Character statistics."""

    strength: int = 10
    agility: int = 10
    intelligence: int = 10
    defense: int = 5


@dataclass
class Character:
    """Player character with stats, HP, XP, and inventory."""

    name: str
    char_class: CharacterClass
    level: int = 1
    xp: int = 0
    xp_to_next: int = 100
    hp: int = field(init=False)
    max_hp: int = field(init=False)
    mp: int = field(init=False)
    max_mp: int = field(init=False)
    stats: CharacterStats = field(default_factory=CharacterStats)
    inventory: list[dict] = field(default_factory=list)
    equipped: dict[str, Optional[dict]] = field(default_factory=dict)
    current_room: str = "entrance"
    gold: int = 0

    def __post_init__(self):
        self._apply_class_stats()
        self.max_hp = 50 + (self.stats.strength * 5)
        self.hp = self.max_hp
        self.max_mp = 20 + (self.stats.intelligence * 5)
        self.mp = self.max_mp
        self.equipped = {"weapon": None, "armor": None}

    def _apply_class_stats(self):
        """Apply stat bonuses based on character class."""
        bonuses = {
            CharacterClass.WARRIOR: {"strength": 15, "agility": 8, "intelligence": 5, "defense": 10},
            CharacterClass.MAGE: {"strength": 5, "agility": 8, "intelligence": 15, "defense": 3},
            CharacterClass.ROGUE: {"strength": 8, "agility": 15, "intelligence": 8, "defense": 5},
        }
        bonus = bonuses.get(self.char_class, {})
        self.stats.strength = bonus.get("strength", 10)
        self.stats.agility = bonus.get("agility", 10)
        self.stats.intelligence = bonus.get("intelligence", 10)
        self.stats.defense = bonus.get("defense", 5)

    def get_attack_damage(self) -> int:
        """Calculate attack damage."""
        base = self.stats.strength
        weapon_bonus = 0
        if self.equipped.get("weapon"):
            weapon_bonus = self.equipped["weapon"].get("damage", 0)
        return base + weapon_bonus + (self.level * 2)

    def take_damage(self, damage: int) -> int:
        """Apply damage after defense reduction. Returns actual damage taken."""
        defense = self.stats.defense
        if self.equipped.get("armor"):
            defense += self.equipped["armor"].get("defense", 0)

        actual_damage = max(1, damage - defense // 2)
        self.hp = max(0, self.hp - actual_damage)
        return actual_damage

    def heal(self, amount: int) -> None:
        """Heal HP."""
        self.hp = min(self.max_hp, self.hp + amount)

    def restore_mp(self, amount: int) -> None:
        """Restore MP."""
        self.mp = min(self.max_mp, self.mp + amount)

    def add_xp(self, amount: int) -> bool:
        """Add XP and level up if threshold reached. Returns True if leveled up."""
        self.xp += amount
        if self.xp >= self.xp_to_next:
            self._level_up()
            return True
        return False

    def _level_up(self) -> None:
        """Level up the character."""
        self.level += 1
        self.xp -= self.xp_to_next
        self.xp_to_next = int(self.xp_to_next * 1.5)

        # Increase stats
        self.stats.strength += 2
        self.stats.agility += 2
        self.stats.intelligence += 2
        self.stats.defense += 1

        # Increase HP/MP
        self.max_hp += 10
        self.hp = self.max_hp
        self.max_mp += 5
        self.mp = self.max_mp

    def add_item(self, item: dict) -> None:
        """Add item to inventory."""
        self.inventory.append(item)

    def remove_item(self, item_name: str) -> bool:
        """Remove item from inventory."""
        for item in self.inventory:
            if item["name"].lower() == item_name.lower():
                self.inventory.remove(item)
                return True
        return False

    def equip(self, item: dict) -> str:
        """Equip an item."""
        slot = item.get("slot")
        if slot not in ["weapon", "armor"]:
            return "Cannot equip this item."

        # Unequip current
        if self.equipped.get(slot):
            old_item = self.equipped[slot]
            self.inventory.append(old_item)

        self.equipped[slot] = item
        self.remove_item(item["name"])
        return f"Equipped {item['name']}."

    def to_dict(self) -> dict:
        """Convert character to dictionary for JSON serialization."""
        return {
            "name": self.name,
            "class": self.char_class.value,
            "level": self.level,
            "xp": self.xp,
            "xp_to_next": self.xp_to_next,
            "hp": self.hp,
            "max_hp": self.max_hp,
            "mp": self.mp,
            "max_mp": self.max_mp,
            "stats": {
                "strength": self.stats.strength,
                "agility": self.stats.agility,
                "intelligence": self.stats.intelligence,
                "defense": self.stats.defense,
            },
            "inventory": self.inventory,
            "equipped": self.equipped,
            "current_room": self.current_room,
            "gold": self.gold,
        }


# Item definitions
ITEMS = {
    "rusty_sword": {"name": "Rusty Sword", "slot": "weapon", "damage": 5, "value": 10},
    "iron_sword": {"name": "Iron Sword", "slot": "weapon", "damage": 10, "value": 25},
    "magic_staff": {"name": "Magic Staff", "slot": "weapon", "damage": 12, "value": 40, "mp_bonus": 10},
    "dagger": {"name": "Dagger", "slot": "weapon", "damage": 8, "value": 15},
    "leather_armor": {"name": "Leather Armor", "slot": "armor", "defense": 3, "value": 15},
    "chainmail": {"name": "Chainmail", "slot": "armor", "defense": 7, "value": 35},
    "health_potion": {"name": "Health Potion", "type": "consumable", "heal": 25, "value": 10},
    "mana_potion": {"name": "Mana Potion", "type": "consumable", "restore": 15, "value": 10},
    "torch": {"name": "Torch", "type": "misc", "value": 2},
    "key": {"name": "Dungeon Key", "type": "quest", "value": 0},
    "gem": {"name": "Shiny Gem", "type": "treasure", "value": 50},
    "coin": {"name": "Gold Coin", "type": "treasure", "value": 1},
}
