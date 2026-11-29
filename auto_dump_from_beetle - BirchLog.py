# ============================
# BEETLE UNLOADER (BEETLE -> CHEST)
# Dismounts -> Opens Beetle -> Finds All Containers -> Moves to Target Chest
# ============================

from System.Collections.Generic import List
import sys

# Configuration Serials
BEETLE_SERIAL      = 0x0014D298
BEETLE_PACK_SERIAL = 1107485820  # 0x413FCE9D
TARGET_CHEST_SERIAL = 0x429BF3CB

# Container item visual IDs (covers standard bags, pouches, backpacks, boxes, crates, etc.)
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

DELAY = 600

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
# MAIN UNLOAD EXECUTION
# ============================

# Verify destination chest
target_chest = Items.FindBySerial(TARGET_CHEST_SERIAL)
if not target_chest:
    Player.HeadMessage(33, "Target chest not found nearby!")
    sys.exit()

# Open target chest to ensure server container state is sync'd
Items.UseItem(TARGET_CHEST_SERIAL)
Misc.Pause(600)

if open_beetle_pack():
    beetle_pack = Items.FindBySerial(BEETLE_PACK_SERIAL)
    
    if not beetle_pack or not beetle_pack.Contains:
        Player.HeadMessage(33, "No items found inside beetle backpack.")
        mount_beetle()
        sys.exit()

    # Find bags/containers inside beetle pack
    bags_to_move = [
        item for item in beetle_pack.Contains 
        if item.IsContainer or item.ItemID in CONTAINER_GRAPHICS
    ]

    if len(bags_to_move) == 0:
        Player.HeadMessage(33, "No bags/containers found in beetle pack.")
    else:
        Player.HeadMessage(65, "Unloading {} bag(s) to chest...".format(len(bags_to_move)))
        for bag in bags_to_move:
            Items.Move(bag, TARGET_CHEST_SERIAL, 0)
            Misc.Pause(DELAY)

        Player.HeadMessage(65, "Unload complete!")

    mount_beetle()
else:
    Player.HeadMessage(33, "Script failed: Unable to open beetle backpack.")