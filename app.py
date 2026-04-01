"""Flask web application for the Dungeon Adventure game."""

from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit
from character import Character, CharacterClass, ITEMS
from world import WORLD, get_random_encounter, SHOP_ITEMS, reset_world
import json

app = Flask(__name__)
app.config["SECRET_KEY"] = "dungeon-secret-key"
socketio = SocketIO(app, cors_allowed_origins="*")

# Store active games
active_games: dict[str, dict] = {}


@app.route("/")
def index():
    """Render the main game page."""
    return render_template("index.html")


@socketio.on("connect")
def handle_connect():
    """Handle client connection."""
    emit("message", {"text": "Welcome to Dungeon Adventure! Create a character to begin."})


@socketio.on("disconnect")
def handle_disconnect():
    """Handle client disconnection."""
    sid = request.sid
    if sid in active_games:
        del active_games[sid]


@socketio.on("create_character")
def handle_create_character(data):
    """Create a new character."""
    name = data.get("name", "Adventurer")
    char_class_str = data.get("char_class", "warrior").lower()

    try:
        char_class = CharacterClass(char_class_str)
    except ValueError:
        char_class = CharacterClass.WARRIOR

    character = Character(name=name, char_class=char_class)
    sid = request.sid

    active_games[sid] = {
        "character": character,
        "world": WORLD,
        "in_combat": False,
        "current_enemy": None,
    }

    # Reset world for new game
    reset_world()

    emit("character_created", {
        "message": f"Welcome, {name} the {char_class.value.title()}!",
        "character": character.to_dict(),
    })

    # Send initial room
    room = WORLD["entrance"]
    room.visited = True
    emit("room_update", room.to_dict())


@socketio.on("command")
def handle_command(data):
    """Handle game commands."""
    sid = request.sid
    if sid not in active_games:
        emit("message", {"text": "Please create a character first!"})
        return

    game = active_games[sid]
    character = game["character"]
    command = data.get("command", "").strip().lower()

    if game["in_combat"]:
        handle_combat_command(game, command)
        return

    parts = command.split(maxsplit=1)
    if not parts:
        return

    action = parts[0]
    argument = parts[1] if len(parts) > 1 else ""

    if action == "go" or action in ["north", "south", "east", "west", "up", "down"]:
        direction = argument if action == "go" else action
        handle_move(game, direction)
    elif action in ["look", "l"]:
        handle_look(game)
    elif action in ["take", "get", "pick"]:
        handle_take(game, argument)
    elif action == "equip":
        handle_equip(game, argument)
    elif action in ["inventory", "i", "inv"]:
        handle_inventory(game)
    elif action == "use":
        handle_use(game, argument)
    elif action == "status":
        handle_status(game)
    elif action in ["attack", "fight"]:
        handle_start_combat(game)
    elif action == "shop":
        handle_shop(game)
    elif action == "buy":
        handle_buy(game, argument)
    elif action == "sell":
        handle_sell(game, argument)
    elif action in ["help", "?"]:
        handle_help()
    else:
        emit("message", {"text": f"Unknown command: '{command}'. Type 'help' for available commands."})

    # Update character after command
    emit("character_update", character.to_dict())


def handle_move(game: dict, direction: str):
    """Handle movement."""
    character = game["character"]
    room = WORLD[character.current_room]

    if direction not in room.exits:
        emit("message", {"text": f"You can't go {direction}."})
        return

    next_room_id = room.exits[direction]
    next_room = WORLD[next_room_id]

    # Check for locked door
    if next_room.locked and next_room.requires_item:
        has_key = any(item.get("type") == "quest" and "key" in item["name"].lower()
                     for item in character.inventory)
        if not has_key:
            emit("message", {"text": "The door is locked. You need a key."})
            return
        else:
            emit("message", {"text": "You use the key to unlock the door!"})
            next_room.locked = False

    # Move character
    character.current_room = next_room_id
    next_room.visited = True

    # Random encounter in hallway
    if next_room_id == "hallway" and not next_room.enemy:
        encounter = get_random_encounter()
        if encounter:
            next_room.enemy = encounter
            game["in_combat"] = True
            game["current_enemy"] = encounter
            emit("message", {"text": f"⚔️ Random encounter! A {encounter.name} appears!"})
            emit("combat_start", {
                "enemy": {
                    "name": encounter.name,
                    "hp": encounter.hp,
                    "max_hp": encounter.max_hp,
                    "description": encounter.description,
                }
            })

    emit("room_update", next_room.to_dict())

    # Check for enemy
    if next_room.enemy and next_room.enemy.hp > 0:
        game["in_combat"] = True
        game["current_enemy"] = next_room.enemy
        emit("message", {"text": f"⚔️ A {next_room.enemy.name} attacks you!"})
        emit("combat_start", {
            "enemy": {
                "name": next_room.enemy.name,
                "hp": next_room.enemy.hp,
                "max_hp": next_room.enemy.max_hp,
                "description": next_room.enemy.description,
            }
        })


def handle_look(game: dict):
    """Handle look command."""
    character = game["character"]
    room = WORLD[character.current_room]
    emit("room_update", room.to_dict())


def handle_take(game: dict, item_name: str):
    """Handle take command."""
    character = game["character"]
    room = WORLD[character.current_room]

    if not item_name:
        emit("message", {"text": "Take what?"})
        return

    found_item = None
    for item_id in room.items:
        item = ITEMS.get(item_id, {"name": item_id})
        if item_name.lower() in item["name"].lower():
            found_item = item_id
            break

    if found_item:
        room.items.remove(found_item)
        item_data = ITEMS[found_item].copy()
        character.add_item(item_data)
        emit("message", {"text": f"📦 Picked up: {item_data['name']}"})
    else:
        emit("message", {"text": f"There is no '{item_name}' here."})


def handle_equip(game: dict, item_name: str):
    """Handle equip command."""
    character = game["character"]

    if not item_name:
        emit("message", {"text": "Equip what?"})
        return

    for item in character.inventory:
        if item_name.lower() in item["name"].lower():
            result = character.equip(item)
            emit("message", {"text": f"🗡️ {result}"})
            return

    emit("message", {"text": f"You don't have '{item_name}' in your inventory."})


def handle_inventory(game: dict):
    """Handle inventory command."""
    character = game["character"]
    items = [item["name"] for item in character.inventory]

    if not items:
        emit("message", {"text": "Your inventory is empty."})
    else:
        emit("message", {"text": f"📦 Inventory: {', '.join(items)}"})

    equipped = character.equipped
    if equipped.get("weapon"):
        emit("message", {"text": f"🗡️ Weapon: {equipped['weapon']['name']}"})
    if equipped.get("armor"):
        emit("message", {"text": f"🛡️ Armor: {equipped['armor']['name']}"})


def handle_use(game: dict, item_name: str):
    """Handle use command."""
    character = game["character"]

    if not item_name:
        emit("message", {"text": "Use what?"})
        return

    for item in character.inventory:
        if item_name.lower() in item["name"].lower():
            if item.get("type") == "consumable":
                if "heal" in item:
                    character.heal(item["heal"])
                    character.remove_item(item["name"])
                    emit("message", {"text": f"🧪 Used {item['name']}. Healed {item['heal']} HP!"})
                elif "restore" in item:
                    character.restore_mp(item["restore"])
                    character.remove_item(item["name"])
                    emit("message", {"text": f"🧪 Used {item['name']}. Restored {item['restore']} MP!"})
            else:
                emit("message", {"text": f"You can't use {item['name']}."})
            return

    emit("message", {"text": f"You don't have '{item_name}'."})


def handle_status(game: dict):
    """Handle status command."""
    character = game["character"]
    emit("character_update", character.to_dict())


def handle_start_combat(game: dict):
    """Start combat with room enemy."""
    character = game["character"]
    room = WORLD[character.current_room]

    if not room.enemy or room.enemy.hp <= 0:
        emit("message", {"text": "There is nothing to fight here."})
        return

    game["in_combat"] = True
    game["current_enemy"] = room.enemy
    emit("combat_start", {
        "enemy": {
            "name": room.enemy.name,
            "hp": room.enemy.hp,
            "max_hp": room.enemy.max_hp,
            "description": room.enemy.description,
        }
    })


def handle_combat_command(game: dict, command: str):
    """Handle combat commands."""
    character = game["character"]
    enemy = game["current_enemy"]

    if command in ["attack", "hit", "strike", "a"]:
        # Player attacks
        damage = character.get_attack_damage()
        enemy.take_damage(damage)
        emit("combat_action", {
            "text": f"⚔️ You hit {enemy.name} for {damage} damage!",
            "enemy_hp": enemy.hp,
            "enemy_max_hp": enemy.max_hp,
        })

        if not enemy.is_alive():
            # Enemy defeated
            leveled = character.add_xp(enemy.xp_reward)
            character.gold += enemy.gold_reward

            emit("message", {"text": f"💀 You defeated {enemy.name}!"})
            emit("message", {"text": f"⭐ Gained {enemy.xp_reward} XP and {enemy.gold_reward} gold!"})

            if leveled:
                emit("message", {"text": f"🎉 LEVEL UP! You are now level {character.level}!"})

            # Clear enemy from room
            room = WORLD[character.current_room]
            room.enemy = None
            game["in_combat"] = False
            game["current_enemy"] = None
            emit("combat_end", {})
            return

        # Enemy attacks back
        damage_taken = enemy.damage
        actual_damage = character.take_damage(damage_taken)
        emit("combat_action", {
            "text": f"🩸 {enemy.name} hits you for {actual_damage} damage!",
            "enemy_hp": enemy.hp,
            "enemy_max_hp": enemy.max_hp,
            "player_hp": character.hp,
            "player_max_hp": character.max_hp,
        })

        if character.hp <= 0:
            emit("message", {"text": "💀 You have been defeated! Game Over."})
            emit("game_over", {})
            game["in_combat"] = False

    elif command in ["flee", "run", "escape"]:
        game["in_combat"] = False
        game["current_enemy"] = None
        emit("message", {"text": "🏃 You fled from combat!"})
        emit("combat_end", {})

    elif command in ["use", "heal"]:
        # Auto-use health potion if available
        for item in character.inventory:
            if "health" in item["name"].lower():
                character.heal(item.get("heal", 25))
                character.remove_item(item["name"])
                emit("message", {"text": f"🧪 Used {item['name']}!"})
                return
        emit("message", {"text": "No healing items!"})


def handle_shop(game: dict):
    """Show shop items."""
    character = game["character"]
    room = WORLD[character.current_room]

    if not room.shop:
        emit("message", {"text": "There is no shop here."})
        return

    items_text = "Shop items:\n"
    for item in SHOP_ITEMS:
        items_text += f"  - {item['name']}: {item['price']} gold\n"

    items_text += f"\nYour gold: {character.gold}"
    emit("shop_open", {"items": SHOP_ITEMS, "gold": character.gold})


def handle_buy(game: dict, item_name: str):
    """Buy an item from the shop."""
    character = game["character"]
    room = WORLD[character.current_room]

    if not room.shop:
        return

    if not item_name:
        emit("message", {"text": "Buy what?"})
        return

    for shop_item in SHOP_ITEMS:
        if item_name.lower() in shop_item["name"].lower():
            if character.gold >= shop_item["price"]:
                character.gold -= shop_item["price"]
                item_data = shop_item.copy()
                item_data["name"] = item_data.pop("id")
                character.add_item(item_data)
                emit("message", {"text": f"💰 Bought {shop_item['name']} for {shop_item['price']} gold!"})
            else:
                emit("message", {"text": "Not enough gold!"})
            return

    emit("message", {"text": f"Shop doesn't sell '{item_name}'."})


def handle_sell(game: dict, item_name: str):
    """Sell an item to the shop."""
    character = game["character"]
    room = WORLD[character.current_room]

    if not room.shop:
        return

    if not item_name:
        emit("message", {"text": "Sell what?"})
        return

    for item in character.inventory:
        if item_name.lower() in item["name"].lower():
            sell_price = item.get("value", 5) // 2
            character.gold += sell_price
            character.remove_item(item["name"])
            emit("message", {"text": f"💰 Sold {item['name']} for {sell_price} gold!"})
            return

    emit("message", {"text": f"You don't have '{item_name}'."})


def handle_help():
    """Show help message."""
    help_text = """
Commands:
  go [direction] - Move (north, south, east, west, up, down)
  look         - Look around
  take [item]  - Pick up item
  equip [item] - Equip weapon/armor
  use [item]   - Use item
  inventory    - Show inventory
  status       - Show character stats
  attack       - Start combat
  shop         - Open shop (at merchant)
  buy [item]   - Buy from shop
  sell [item]  - Sell to shop
  help         - Show this help

In combat:
  attack       - Attack enemy
  flee         - Run away
  use          - Use healing potion
"""
    emit("message", {"text": help_text})


if __name__ == "__main__":
    socketio.run(app, debug=True, host="0.0.0.0", port=5000)
