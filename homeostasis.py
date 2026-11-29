# UO Forever - Auto Pouch & Stamina Script for Razor Enhanced
from System.Collections.Generic import List

# Configuration
POUCH_ID = 0x0E79          # Trapped Pouch Item ID
STAM_POT_ID = 0x0F0B       # Refresh / Total Refresh Potion ID
STAM_THRESHOLD = 5         # Drink potion when stamina is below this value
LOOP_DELAY = 250           # Delay in milliseconds between checks (250ms = 0.25s)
ACTION_COOLDOWN = 1000     # Delay after using an item to respect UO object delay (1000ms = 1s)

def use_item_by_id(item_id, hue=-1):
    """Finds an item in the player's backpack by ID (and optional hue) and double-clicks it."""
    item = Items.FindByID(item_id, hue, Player.Backpack.Serial, True)
    if item:
        Items.UseItem(item)
        return True
    return False

def main():
    Misc.SendMessage("Auto-Pouch & Stamina Script Started.", 68)
    
    while not Player.IsGhost:
        # 1. Check if Paralyzed
        if Player.Paralized:
            # Note: On UO Forever, trapped pouches usually have a specific hue (often 0x0026 for red/trapped)
            # Leaving hue=-1 will pop any pouch (0x0E79) in your pack. 
            # Change -1 to 0x0026 if you only want to pop red-hued pouches.
            if use_item_by_id(POUCH_ID, -1):
                Misc.SendMessage("Popped pouch to break paralyze!", 33)
                Misc.Pause(ACTION_COOLDOWN)
            else:
                Misc.SendMessage("WARNING: Paralyzed, but no pouch (0x0E79) found!", 33)
                Misc.Pause(LOOP_DELAY)

        # 2. Check if Stamina is less than 5
        if Player.Stam < STAM_THRESHOLD:
            if use_item_by_id(STAM_POT_ID, -1):
                Misc.SendMessage("Drank stamina potion!", 53)
                Misc.Pause(ACTION_COOLDOWN)
            else:
                Misc.SendMessage("WARNING: Low stamina, but no potion (0x0F0B) found!", 33)
                Misc.Pause(LOOP_DELAY)

        Misc.Pause(LOOP_DELAY)

# Run the script
main()