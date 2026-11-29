import time

# Wizard Hat Mana Cycling for Pet Ability Procs
# Activates only while War Mode is enabled and pauses during spellcasts

HAT_GRAPHIC = 0x1718       # Standard Wizard's Hat ItemID
WEIGHT_BUFFER = 15         # Leaves room so Str drop doesn't overburden you
ACTION_DELAY = 1200        # Pause in ms after equipping/unequipping (1.2 seconds)
LOOP_DELAY = 1000          # Pause in ms between mana checks (1 second)
CAST_LOCKOUT_SEC = 2.0     # Pause duration in seconds after starting a spell

POWER_WORDS = (
    "An ", "In ", "Kal ", "Vas ", "Corp ", "Rel ", "Uus ", "Ort ",
    "Wis ", "Ex ", "Des ", "Jux ", "Nox ", "Ylem ", "Sanct ", "Grav ",
    "Hur ", "Por ", "Tym ", "Zen ", "Mani ", "Vilem ", "Flam ", "Lor "
)

last_cast_time = 0.0

def is_casting():
    global last_cast_time
    
    # 1. Pause if a spell target cursor is active
    if Target.HasTarget():
        last_cast_time = 0.0
        return True
        
    # 2. Check recent journal entries spoken by YOUR character
    entries = Journal.GetJournalEntry(0)
    if entries:
        for entry in entries[-5:]:
            if entry.Serial == Player.Serial:
                text = entry.Text.strip()
                for word in POWER_WORDS:
                    if text.startswith(word) or (" " + word) in text:
                        Journal.Clear()
                        last_cast_time = time.time()
                        return True
                        
    # 3. Hold swaps while the spell is actively casting
    if (time.time() - last_cast_time) < CAST_LOCKOUT_SEC:
        return True
        
    return False

def find_hat():
    equipped = Player.GetItemOnLayer("Head")
    if equipped and equipped.ItemID == HAT_GRAPHIC:
        return equipped, True
    
    in_bag = Items.FindByID(HAT_GRAPHIC, -1, Player.Backpack.Serial)
    if in_bag:
        return in_bag, False
        
    return None, False

def run_hat_cycle():
    # Only cycle the hat while in War Mode
    if not Player.WarMode:
        return

    if is_casting():
        return

    hat, is_equipped = find_hat()
    
    if not hat:
        Misc.SendMessage("No Wizard's Hat found on head or in backpack!", 33)
        Misc.Pause(2000)
        return

    # If mana is below 100%, remove the hat
    if Player.Mana < Player.ManaMax:
        if is_equipped:
            Player.UnEquipItemByLayer("Head")
            Misc.Pause(ACTION_DELAY)
            
    # If mana is at 100% and we have safe weight headroom, put the hat on
    elif Player.Mana >= Player.ManaMax:
        if not is_equipped:
            if Player.Weight < (Player.MaxWeight - WEIGHT_BUFFER):
                Player.EquipItem(hat)
                Misc.Pause(ACTION_DELAY)
            else:
                Misc.SendMessage("Too heavy to safely equip Wizard's Hat.", 53)
                Misc.Pause(1500)

# Main Loop
Journal.Clear()
Misc.SendMessage("Starting Wizard Hat Mana Loop (War Mode Only)...", 68)

while not Player.IsGhost:
    run_hat_cycle()
    Misc.Pause(LOOP_DELAY)