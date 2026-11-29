# ============================
# TREASURE CHEST SORTER (NO UNLOCK/OPEN VERSION)
# Direct Sort → Auto-Pause → Move Treasure Bag to Beetle
# ============================

from System.Collections.Generic import List
import sys

# Item IDs
GOLD_ID          = 0x0EED
RECALL_SCROLL_ID = 0x1F4C
EV_SCROLL_ID     = 0x1F5E

ARMOR_IDS        = [0x13BB, 0x13BE, 0x13BF, 0x1410, 0x1411, 0x1412, 0x1413, 0x1414, 0x1415]
WEAPON_IDS       = [0x0F5E, 0x0F5C, 0x13B9, 0x13B6, 0x13B4, 0x13B2, 0x143B, 0x143D, 0x143E]
CLOTHING_IDS     = [0x1515, 0x1516, 0x1517, 0x1518, 0x1EFD, 0x1EFF]
SPELL_SCROLL_IDS = list(range(0x1F2D, 0x1F7D))

# Configuration Serials
BEETLE_SERIAL      = 0x000B8CE4
BEETLE_PACK_SERIAL = 1094876701  # 0x413FCE9D

DELAY              = 600

# ============================
# MOUNT / BEETLE HELPERS
# ============================

def ensure_dismounted():
    """Dismounts player if riding a mount."""
    if Player.Mount:
        Player.HeadMessage(65, "Dismounting player...")
        Mobiles.UseMobile(Player.Serial)
        Misc.Pause(1000)

def mount_beetle():
    """Mounts beetle if player is not currently mounted."""
    if not Player.Mount:
        beetle = Mobiles.FindBySerial(BEETLE_SERIAL)
        if beetle:
            Player.HeadMessage(65, "Mounting beetle...")
            Mobiles.UseMobile(BEETLE_SERIAL)
            Misc.Pause(1000)

def open_beetle_pack():
    """Dismounts, sends context menu request, and verifies container load."""
    ensure_dismounted()

    beetle = Mobiles.FindBySerial(BEETLE_SERIAL)
    if not beetle:
        Player.HeadMessage(33, "Beetle mobile not found nearby!")
        return False

    Player.HeadMessage(65, "Requesting beetle context menu...")
    Misc.WaitForContext(BEETLE_SERIAL, 3000)
    Misc.ContextReply(BEETLE_SERIAL, 10)  # 10 = Open Pack
    Misc.Pause(1500)

    # Force client container sync
    Items.WaitForContents(BEETLE_PACK_SERIAL, 4000)
    Misc.Pause(800)

    pack = Items.FindBySerial(BEETLE_PACK_SERIAL)
    if pack:
        Player.HeadMessage(65, "Beetle pack accessed successfully!")
        return True
    else:
        Player.HeadMessage(33, "Could not locate beetle backpack object.")
        return False

# ============================
# CLASSIFY & MOVE HELPERS
# ============================

def classify_item(item):
    if item.ItemID == GOLD_ID:
        return "treasure"
    if item.ItemID in ARMOR_IDS or item.ItemID in WEAPON_IDS:
        return "treasure"
    if item.ItemID in (RECALL_SCROLL_ID, EV_SCROLL_ID):
        return "treasure"
    if item.ItemID in CLOTHING_IDS or item.ItemID in SPELL_SCROLL_IDS:
        return "junk"

    # DEFAULT → treat unknown items as treasure
    return "treasure"

def move_item_to_bag(item, bag_serial):
    Items.Move(item, bag_serial, 0)
    Misc.Pause(DELAY)

def get_chest_distance(chest, chest_x, chest_y):
    if chest:
        return Misc.Distance(Player.Position.X, Player.Position.Y, chest.Position.X, chest.Position.Y)
    return Misc.Distance(Player.Position.X, Player.Position.Y, chest_x, chest_y)

def wait_until_close(chest_x, chest_y):
    Player.HeadMessage(65, "Sorting paused — too far from chest.")
    while Misc.Distance(Player.Position.X, Player.Position.Y, chest_x, chest_y) > 5:
        Misc.Pause(500)
    Player.HeadMessage(65, "Resuming sorting...")

def stow_treasure_bag_in_beetle(treasure_bag_serial):
    """Executes beetle packing sequence."""
    treasure_bag = Items.FindBySerial(treasure_bag_serial)
    if not treasure_bag:
        Player.HeadMessage(33, "Treasure bag invalid or not found.")
        return

    if open_beetle_pack():
        Player.HeadMessage(65, "Stowing treasure bag in Beetle...")
        Items.Move(treasure_bag_serial, BEETLE_PACK_SERIAL, 0)
        Misc.Pause(DELAY)
        Player.HeadMessage(65, "Move complete. Remounting...")
        mount_beetle()
    else:
        Player.HeadMessage(33, "Failed to stow bag: Unable to open beetle backpack.")

# ============================
# MAIN EXECUTION
# ============================

Player.HeadMessage(65, "Select the treasure chest.")
chest_serial = Target.PromptTarget("Select treasure chest")
chest = Items.FindBySerial(chest_serial)
if not chest:
    Player.HeadMessage(33, "Chest not found.")
    sys.exit()

# Save chest position in case object goes out of range
chest_x = chest.Position.X
chest_y = chest.Position.Y

Player.HeadMessage(65, "Select your TREASURE bag.")
treasure_bag_serial = Target.PromptTarget("Select treasure bag")

Player.HeadMessage(65, "Select your JUNK bag.")
junk_bag_serial = Target.PromptTarget("Select junk bag")

# Initial open & deep refresh
Items.UseItem(chest_serial)
Misc.Pause(600)
Items.WaitForContents(chest_serial, 3000)
Misc.Pause(600)

Player.HeadMessage(65, "Sorting items...")

# ============================
# SORTING LOOP (AUTO-PAUSE)
# ============================

while True:
    chest = Items.FindBySerial(chest_serial)
    dist = get_chest_distance(chest, chest_x, chest_y)

    # 1. AUTO-PAUSE IF TOO FAR OR CHEST NOT IN RANGE
    if dist > 5 or not chest:
        wait_until_close(chest_x, chest_y)
        
        # Verify if chest still exists before attempting to open it
        chest = Items.FindBySerial(chest_serial)
        if not chest:
            Player.HeadMessage(65, "Chest has despawned!")
            break

        # Refresh container safely
        Items.UseItem(chest_serial)
        Misc.Pause(600)
        Items.WaitForContents(chest_serial, 3000)
        Misc.Pause(600)
        chest = Items.FindBySerial(chest_serial)
        
        if not chest:
            Player.HeadMessage(65, "Chest has despawned!")
            break

    # 2. FINISH CHECK (Chest is present but empty)
    if not chest.Contains or len(chest.Contains) == 0:
        Player.HeadMessage(65, "Chest is empty!")
        break

    # 3. SORT ITEMS
    items_to_sort = list(chest.Contains)
    for item in items_to_sort:
        # Check distance mid-sort in case character runs away while picking up
        if get_chest_distance(chest, chest_x, chest_y) > 5:
            break

        cls = classify_item(item)
        target_bag = treasure_bag_serial if cls == "treasure" else junk_bag_serial
        move_item_to_bag(item, target_bag)

    Misc.Pause(DELAY)

# ============================
# POST-SORT STOWING
# ============================

stow_treasure_bag_in_beetle(treasure_bag_serial)