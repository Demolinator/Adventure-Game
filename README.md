# Dungeon Adventure - Web Text RPG

A browser-based text adventure RPG with character classes, combat, and exploration.

## Features

- **Character Classes**: Warrior, Mage, Rogue (each with unique stats)
- **Character System**: HP, MP, XP, Level-up, Equipment, Inventory
- **Combat**: Turn-based battles with enemies
- **Exploration**: Multi-room dungeon with locked doors
- **Merchant**: Buy and sell items
- **Real-time**: WebSocket-based for instant updates

## How to Run

### Option 1: Using uv (Recommended)

```bash
# Install dependencies
uv sync

# Run the game
uv run app.py
```

### Option 2: Using Python directly

```bash
# Install dependencies
pip install flask flask-socketio python-socketio eventlet

# Run the game
python app.py
```

Then open your browser to: `http://localhost:5000`

## Game Commands

| Command | Description |
|---------|-------------|
| `go [direction]` | Move (north, south, east, west, up, down) |
| `look` | Look around the room |
| `take [item]` | Pick up an item |
| `equip [item]` | Equip weapon/armor |
| `use [item]` | Use a consumable item |
| `inventory` | Show inventory |
| `status` | Show character stats |
| `attack` | Attack enemy in room |
| `shop` | Open merchant (at merchant) |
| `buy [item]` | Buy from merchant |
| `sell [item]` | Sell to merchant |
| `help` | Show help |

## Project Structure

```
.
├── app.py              # Flask + SocketIO backend
├── character.py        # Character class and items
├── world.py            # Rooms, enemies, world data
├── templates/
│   └── index.html      # Main game page
├── static/
│   ├── css/
│   │   └── style.css   # Game styles
│   └── js/
│       └── game.js     # Frontend game logic
├── pyproject.toml      # Project dependencies
└── README.md
```

## Character Classes

| Class | HP | Strength | Agility | Intelligence | Defense |
|-------|----|----------|---------|--------------|---------|
| **Warrior** | High | 15 | 8 | 5 | 10 |
| **Mage** | Low | 5 | 8 | 15 | 3 |
| **Rogue** | Medium | 8 | 15 | 8 | 5 |

## Game Goal

Explore the dungeon, defeat enemies, collect the key from the boss, and escape to freedom!
