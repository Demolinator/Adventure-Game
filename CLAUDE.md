# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a web-based text adventure RPG called "Dungeon Adventure". It's a Flask + SocketIO application with a character system, turn-based combat, and dungeon exploration.

## Development Environment

- **Python version**: 3.14 (specified in `.python-version`)
- **Package manager**: uv
- **Framework**: Flask with Flask-SocketIO for WebSocket communication
- **Frontend**: Vanilla HTML/CSS/JS (no build step required)

### Commands

```bash
# Install dependencies
uv sync

# Run the web server
uv run app.py

# Access the game
# Open browser to http://localhost:5000
```

## Project Structure

```
.
├── app.py              # Flask app, SocketIO handlers, game commands
├── character.py        # Character dataclass, stats, inventory, equipment
├── world.py            # Room definitions, enemy classes, world state
├── main.py             # Original CLI game (deprecated)
├── game.py             # Original CLI game logic (deprecated)
├── rooms.py            # Original room definitions (deprecated)
├── player.py           # Original player class (deprecated)
├── templates/
│   └── index.html      # Main game interface
├── static/
│   ├── css/
│   │   └── style.css   # Dark theme styling
│   └── js/
│       └── game.js     # SocketIO client, UI updates
├── pyproject.toml
└── uv.lock
```

## Architecture

### Backend (app.py)

**SocketIO Events:**
- `create_character` - Creates Character, initializes game state
- `command` - Parses text commands, delegates to handlers

**Game State:**
```python
active_games[sid] = {
    "character": Character,
    "in_combat": bool,
    "current_enemy": Enemy | None
}
```

**Command Handlers:**
- `handle_move()` - Movement with locked doors, random encounters
- `handle_take()` - Pick up items
- `handle_equip()` - Equip weapon/armor
- `handle_combat_command()` - Attack, flee, heal in combat
- `handle_shop()` - Buy/sell items

### Character System (character.py)

**CharacterClass Enum:** WARRIOR, MAGE, ROGUE

**Character Stats:**
- `hp`, `mp`, `xp`, `level` - Standard RPG stats
- `stats` (strength, agility, intelligence, defense)
- `inventory` - List of item dicts
- `equipped` - {weapon, armor} slots

**Key Methods:**
- `get_attack_damage()` - Calculates damage with weapon bonus
- `take_damage()` - Applies damage minus defense
- `add_xp()` - XP gain with level-up check
- `equip()` - Moves item from inventory to slot

**Items:** Defined in `ITEMS` dict with `slot`, `damage`, `defense`, `value`

### World (world.py)

**Room Dataclass:**
- `id`, `name`, `description`
- `exits: dict[str, str]` - direction → room_id
- `items: list[str]` - Item IDs available
- `enemy: Enemy | None` - Optional enemy
- `locked: bool`, `requires_item: str` - Locked doors
- `shop: bool` - Merchant flag

**WORLD dict:** Contains all rooms indexed by ID

**Enemies:** Goblin, Skeleton, Orc, Dark Mage, Dungeon Master (boss)

### Frontend (static/js/game.js)

**SocketIO Events:**
- `character_created` - Switches from creation to game screen
- `room_update` - Updates room display
- `character_update` - Updates stats bars, inventory
- `combat_start/end` - Shows/hides combat panel
- `shop_open` - Displays shop interface

**State:**
```javascript
gameState = {
    inCombat: boolean,
    currentRoom: object,
    inventory: array,
    gold: number
}
```

## Adding Content

### New Enemy

Add to `world.py`:
```python
def create_my_enemy() -> Enemy:
    return Enemy(
        name="My Enemy",
        hp=40, max_hp=40,
        damage=10,
        xp_reward=40,
        gold_reward=15,
        description="A scary enemy!"
    )
```

Then assign to a room in `reset_world()`.

### New Item

Add to `character.py` `ITEMS` dict:
```python
"my_weapon": {
    "name": "My Weapon",
    "slot": "weapon",
    "damage": 15,
    "value": 50
}
```

Then add to room's `items` list in `world.py`.

### New Room

Add to `WORLD` dict in `world.py`, connect via `exits` from existing rooms.

## Data Flow

1. Client sends `create_character` → Server creates Character, stores in `active_games`
2. Client sends `command` → Server parses, updates state, emits events
3. Server emits `character_update` / `room_update` → Client updates DOM
4. Combat: `combat_start` → Client shows combat UI → Commands go to `handle_combat_command`

## WebSocket Events Reference

**Client → Server:**
- `create_character` `{name, char_class}`
- `command` `{command}`

**Server -> Client:**
- `message` `{text}` - General messages
- `character_created` `{message, character}`
- `character_update` `{...character data}`
- `room_update` `{id, name, description, exits, items, ...}`
- `combat_start` `{enemy: {name, hp, max_hp, description}}`
- `combat_action` `{text, enemy_hp, ...}`
- `combat_end` `{}`
- `shop_open` `{items, gold}`
- `game_over` `{}`
