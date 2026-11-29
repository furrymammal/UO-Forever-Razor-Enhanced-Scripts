import time

# Container Serials
SOURCE_CONTAINER = 0x410AD587
PLATE_CONTAINER  = 0x403D7A63
LEATHER_CONTAINER = 0x403D7A5D
SKELETON_CONTAINER = 0x403D7A5A

# Move delay in milliseconds
MOVE_DELAY = 600

# Graphic IDs for Armor Types
PLATE_GRAPHICS = [
    0x1410, 0x1417,  # Platemail Arms
    0x1411, 0x1418,  # Platemail Legs
    0x1412, 0x141D,  # Helm / Bascinet / Close Helm
    0x1413, 0x141A,  # Platemail Gorget
    0x1414, 0x1416,  # Platemail Gloves
    0x1415, 0x1419,  # Platemail Chest
    0x1C04, 0x1C05,  # Female Plate
    0x1408,          # Close Helm
    0x140C,          # Bascinet
    0x140A,          # Helmet
    0x140E,          # Norse Helm
    0x1B76,          # Heater Shield
    0x1B74           # Kite Shield
]

LEATHER_GRAPHICS = [
    0x13C6, 0x13CD,  # Leather Gloves
    0x13C7, 0x13CE,  # Leather Gorget
    0x13CB, 0x13D2,  # Leather Leggings
    0x13CC, 0x13D3,  # Leather Tunic
    0x13D4, 0x13D5,  # Leather Sleeves
    0x1DB9, 0x1DBA,  # Leather Cap
    0x1C06, 0x1C07,  # Female Leather Armor
    0x1C0A, 0x1C0B,  # Leather Bustier
    0x1C08, 0x1C09,  # Leather Skirt
    0x1C00           # Leather Shorts / Loincloth
]

SKELETON_GRAPHICS = [
    0x1450, 0x1452,  # Bone Helm
    0x144E, 0x1453,  # Bone Arms
    0x1451, 0x1456,  # Bone Chest
    0x1452, 0x1457,  # Bone Gloves
    0x1455, 0x1454   # Bone Legs
]

def organize_armor():
    # Ensure source container is open/loaded
    Items.UseItem(SOURCE_CONTAINER)
    Misc.Pause(MOVE_DELAY)

    source_box = Items.FindBySerial(SOURCE_CONTAINER)
    if not source_box:
        Misc.SendMessage("Source container not found!", 33)
        return

    moved_count = 0

    for item in source_box.Contains:
        target_container = None

        if item.ItemID in PLATE_GRAPHICS:
            target_container = PLATE_CONTAINER
        elif item.ItemID in LEATHER_GRAPHICS:
            target_container = LEATHER_CONTAINER
        elif item.ItemID in SKELETON_GRAPHICS:
            target_container = SKELETON_CONTAINER

        if target_container:
            Items.Move(item, target_container, 0)
            Misc.Pause(MOVE_DELAY)
            moved_count += 1

    Misc.SendMessage(f"Sorting complete! Moved {moved_count} items.", 68)

organize_armor()