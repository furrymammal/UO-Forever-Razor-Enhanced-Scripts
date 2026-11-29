# ============================
# BEETLE UNLOADER (BEETLE -> CHESTS)
# Dismounts -> Opens Beetle -> Finds Containers & Gold -> Unloads to Target Chests
# Handles Gold Routing (0x40CF793F) & Container Failover (0x429BF3CB -> 0x406E1B7C)
# ============================

from System.Collections.Generic import List
import sys

# Configuration Serials
BEETLE_SERIAL       = 0x000B8CE4
BEETLE_PACK_SERIAL  = 1094876701  # 0x413FCE9D

# Chest Destinations
GOLD_CHEST_SERIAL    = 0x40CF793F
TARGET_CHEST_SERIALS = [0x429BF3CB, 0x406E1B7C]

# Item IDs
GOLD_ITEM_ID = 0x0EED
CONTAINER_GRAPHICS = [
    0x0E75,  # Backpack
    0x0E76,  # Bag
    0x0E79,  # Pouch
    0x09B0,  # Belt Pouch
    0x0E7D,  # Wooden Box
    0x0E80,  # Brass Box
    0x0E77,  # Barrel
    0x0E3C,  # Large Crate
    0x0E3E   # Small Crate
]

DELAY = 800
full_chests = set()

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
# CHEST MANAGEMENT HELPERS
# ============================

def get_available_chest():
    """Returns the first non-full container chest that exists within reach, opening it to sync."""
    for chest_serial in TARGET_CHEST_SERIALS:
        if chest_serial in full_chests:
            continue

        chest = Items.FindBySerial(chest_serial)
        if not chest:
            Player.HeadMessage(33, f"Chest {hex(chest_serial)} not found nearby!")
            continue

        if chest.OnGround and Player.DistanceTo(chest) > 2:
            Player.HeadMessage(33, f"Chest {hex(chest_serial)} is too far away!")
            continue

        Items.UseItem(chest_serial)
        Misc.Pause(600)

        return chest_serial

    Player.HeadMessage(33, "ALL TARGET CONTAINER CHESTS ARE FULL OR UNAVAILABLE!")
    return None

def move_item_with_full_check(item):
    """Moves container item to available chest and handles container full failover."""
    destination = get_available_chest()
    if not destination:
        return False

    Journal.Clear()
    Items.Move(item, destination, 0)
    Misc.Pause(DELAY)

    if Journal.SearchByType("That container cannot hold more items.", "System") or \
       Journal.Search("That container cannot hold more items."):
        
        Player.HeadMessage(33, f"Chest {hex(destination)} is full! Switching to backup...")
        full_chests.add(destination)

        next_destination = get_available_chest()
        if next_destination and next_destination != destination:
            Items.Move(item, next_destination, 0)
            Misc.Pause(DELAY)
            return True
        else:
            return False

    return True

def move_gold(gold_item):
    """Moves gold stack to dedicated gold chest."""
    gold_chest = Items.FindBySerial(GOLD_CHEST_SERIAL)
    if not gold_chest:
        Player.HeadMessage(33, f"Gold chest {hex(GOLD_CHEST_SERIAL)} not found nearby!")
        return False

    if gold_chest.OnGround and Player.DistanceTo(gold_chest) > 2:
        Player.HeadMessage(33, f"Gold chest {hex(GOLD_CHEST_SERIAL)} is too far away!")
        return False

    Player.HeadMessage(65, "Moving gold to gold chest...")
    Items.Move(gold_item, GOLD_CHEST_SERIAL, 0)
    Misc.Pause(DELAY)
    return True

# ============================
# MAIN UNLOAD EXECUTION
# ============================

if open_beetle_pack():
    beetle_pack = Items.FindBySerial(BEETLE_PACK_SERIAL)
    
    if not beetle_pack or not beetle_pack.Contains:
        Player.HeadMessage(33, "No items found inside beetle backpack.")
        mount_beetle()
        sys.exit()

    # Separate items into gold stacks and container items
    gold_items = [
        item for item in beetle_pack.Contains 
        if item.ItemID == GOLD_ITEM_ID
    ]

    bags_to_move = [
        item for item in beetle_pack.Contains 
        if item.IsContainer or item.ItemID in CONTAINER_GRAPHICS
    ]

    if len(gold_items) == 0 and len(bags_to_move) == 0:
        Player.HeadMessage(33, "No gold or bags found in beetle pack.")
    else:
        # 1. Unload Gold
        if gold_items:
            Player.HeadMessage(65, f"Found {len(gold_items)} gold stack(s). Unloading...")
            for g in gold_items:
                move_gold(g)

        # 2. Unload Containers / Bags
        if bags_to_move:
            Player.HeadMessage(65, f"Unloading {len(bags_to_move)} bag(s) across target chest(s)...")
            for bag in bags_to_move:
                success = move_item_with_full_check(bag)
                if not success:
                    Player.HeadMessage(33, "Container unload halted: No remaining valid chests.")
                    break

        Player.HeadMessage(65, "Unload operation completed!")

    mount_beetle()
else:
    Player.HeadMessage(33, "Script failed: Unable to open beetle backpack.")