// Dungeon Adventure - Game Client

const socket = io();

// Game State
let gameState = {
    inCombat: false,
    currentRoom: null,
    inventory: [],
    gold: 0,
};

// DOM Elements
const screens = {
    creation: document.getElementById('character-creation'),
    game: document.getElementById('game-screen'),
};

// Character Creation
const charNameInput = document.getElementById('char-name');
const classCards = document.querySelectorAll('.class-card');
const startBtn = document.getElementById('start-btn');

let selectedClass = 'warrior';

// Class selection
classCards.forEach(card => {
    card.addEventListener('click', () => {
        classCards.forEach(c => c.classList.remove('selected'));
        card.classList.add('selected');
        selectedClass = card.dataset.class;
    });
});

// Start game
startBtn.addEventListener('click', () => {
    const name = charNameInput.value.trim() || 'Adventurer';
    socket.emit('create_character', {
        name: name,
        char_class: selectedClass
    });
});

// Socket Event Handlers
socket.on('message', (data) => {
    addLogEntry(data.text);
});

socket.on('character_created', (data) => {
    addLogEntry(data.message);
    updateCharacterPanel(data.character);
    screens.creation.classList.add('hidden');
    screens.game.classList.remove('hidden');
});

socket.on('room_update', (room) => {
    updateRoomDisplay(room);
    gameState.currentRoom = room;
});

socket.on('character_update', (character) => {
    updateCharacterPanel(character);
});

socket.on('combat_start', (data) => {
    gameState.inCombat = true;
    showCombatPanel(data.enemy);
    addLogEntry(`⚔️ Combat started! A ${data.enemy.name} appears!`, 'combat');
});

socket.on('combat_action', (data) => {
    addLogEntry(data.text, 'combat');
    updateCombatDisplay(data);
});

socket.on('combat_end', () => {
    gameState.inCombat = false;
    hideCombatPanel();
});

socket.on('shop_open', (data) => {
    showShopPanel(data.items, data.gold);
});

socket.on('game_over', () => {
    setTimeout(() => {
        location.reload();
    }, 3000);
});

// Command Input
const commandInput = document.getElementById('command-input');
const sendBtn = document.getElementById('send-btn');

function sendCommand() {
    const command = commandInput.value.trim();
    if (command) {
        socket.emit('command', { command });
        commandInput.value = '';
    }
}

sendBtn.addEventListener('click', sendCommand);
commandInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        sendCommand();
    }
});

// Quick Action Buttons
document.querySelectorAll('.quick-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        socket.emit('command', { command: btn.dataset.cmd });
    });
});

// Movement Buttons
document.querySelectorAll('.move-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        socket.emit('command', { command: `go ${btn.dataset.dir}` });
    });
});

// Combat Buttons
document.getElementById('attack-btn').addEventListener('click', () => {
    socket.emit('command', { command: 'attack' });
});

document.getElementById('flee-btn').addEventListener('click', () => {
    socket.emit('command', { command: 'flee' });
});

document.getElementById('heal-btn').addEventListener('click', () => {
    socket.emit('command', { command: 'use health potion' });
});

// Shop Close
document.getElementById('close-shop').addEventListener('click', () => {
    document.getElementById('shop-panel').classList.add('hidden');
});

// Quit Button
document.getElementById('quit-btn').addEventListener('click', () => {
    location.reload();
});

// Helper Functions
function addLogEntry(text, type = '') {
    const log = document.getElementById('game-log');
    const entry = document.createElement('div');
    entry.className = `log-entry ${type}`;
    entry.textContent = text;
    log.appendChild(entry);
    log.scrollTop = log.scrollHeight;
}

function updateCharacterPanel(character) {
    // Basic info
    document.getElementById('char-name-display').textContent = character.name;
    document.getElementById('char-class-display').textContent = character.class;
    document.getElementById('char-level').textContent = `Level ${character.level}`;

    // HP Bar
    const hpPercent = (character.hp / character.max_hp) * 100;
    document.getElementById('hp-bar').style.width = `${hpPercent}%`;
    document.getElementById('hp-text').textContent = `${character.hp}/${character.max_hp}`;

    // MP Bar
    const mpPercent = (character.mp / character.max_mp) * 100;
    document.getElementById('mp-bar').style.width = `${mpPercent}%`;
    document.getElementById('mp-text').textContent = `${character.mp}/${character.max_mp}`;

    // XP Bar
    const xpPercent = (character.xp / character.xp_to_next) * 100;
    document.getElementById('xp-bar').style.width = `${xpPercent}%`;
    document.getElementById('xp-text').textContent = `${character.xp}/${character.xp_to_next}`;

    // Gold
    document.getElementById('gold-amount').textContent = character.gold;

    // Stats
    document.getElementById('stat-str').textContent = character.stats.strength;
    document.getElementById('stat-agi').textContent = character.stats.agility;
    document.getElementById('stat-int').textContent = character.stats.intelligence;
    document.getElementById('stat-def').textContent = character.stats.defense;

    // Equipped
    document.getElementById('equip-weapon').textContent =
        character.equipped.weapon ? character.equipped.weapon.name : 'None';
    document.getElementById('equip-armor').textContent =
        character.equipped.armor ? character.equipped.armor.name : 'None';

    // Inventory
    const inventoryList = document.getElementById('inventory-list');
    if (character.inventory.length === 0) {
        inventoryList.innerHTML = '<p class="empty">Empty</p>';
    } else {
        inventoryList.innerHTML = character.inventory.map(item =>
            `<div class="inventory-item">
                <span class="item-name">${item.name}</span>
            </div>`
        ).join('');
    }
}

function updateRoomDisplay(room) {
    document.getElementById('room-name').textContent = room.name;
    document.getElementById('room-description').textContent = room.description;

    // Exits
    const exits = Object.keys(room.exits);
    document.getElementById('exits-list').textContent =
        exits.length > 0 ? exits.join(', ') : 'None';

    // Items
    document.getElementById('items-list').textContent =
        room.items.length > 0 ? room.items.join(', ') : 'None';

    // Combat warning
    if (room.has_enemy) {
        addLogEntry(`⚠️ A ${room.enemy_name} is here!`, 'combat');
    }
}

function showCombatPanel(enemy) {
    document.getElementById('combat-panel').classList.remove('hidden');
    document.getElementById('enemy-name').textContent = enemy.name;
    document.getElementById('enemy-description').textContent = enemy.description;
    updateEnemyHealth(enemy.hp, enemy.max_hp);
}

function hideCombatPanel() {
    document.getElementById('combat-panel').classList.add('hidden');
}

function updateCombatDisplay(data) {
    if (data.enemy_hp !== undefined) {
        updateEnemyHealth(data.enemy_hp, data.enemy_max_hp);
    }
}

function updateEnemyHealth(hp, maxHp) {
    const percent = (hp / maxHp) * 100;
    document.getElementById('enemy-hp-bar').style.width = `${percent}%`;
    document.getElementById('enemy-hp-text').textContent = `${hp}/${maxHp}`;
}

function showShopPanel(items, gold) {
    const shopPanel = document.getElementById('shop-panel');
    const shopItems = document.getElementById('shop-items');

    shopItems.innerHTML = items.map(item => `
        <div class="shop-item">
            <h4>${item.name}</h4>
            <p class="price">💰 ${item.price} gold</p>
            <button onclick="buyItem('${item.name}')">Buy</button>
        </div>
    `).join('');

    shopPanel.classList.remove('hidden');
}

function buyItem(itemName) {
    socket.emit('command', { command: `buy ${itemName}` });
}

// Initial message
addLogEntry('Welcome to Dungeon Adventure! Create a character to begin.', 'system');
