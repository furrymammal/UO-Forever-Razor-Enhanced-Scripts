import time

# --- CONFIGURATION ---
SELL_BAG_CANDIDATES = [0x4C6950BB, 0x0ABB, 0x435188D1, 0x4A836C38]

WEPS = [
    0x0F62, 0x1403, 0x0E87, 0x1405, 0x1401, 0x0F52, 0x13B0, 0x0DF0, 0x1439, 0x1407, 0x0E89, 0x143D, 0x13B4, 0x0E81, 0x13F8,
    0x0F5C, 0x143B, 0x13B9, 0x0F61, 0x1441, 0x13B6, 0x0EC4, 0x13F6, 0x0F5E, 0x13FF, 0x0EC3, 0x0F43, 0x0F45, 0x0F4D, 0x0F4B, 0x143E,
    0x13FB, 0x1443, 0x0F47, 0x0F49, 0x0E85, 0x0E86, 0x13FD, 0x0F50, 0x13B2
]

ARMOR = [
    0x1B72, 0x1B73, 0x1B7B, 0x1B74, 0x1B79, 0x1B7A, 0x1B76, 0x1408, 0x1410, 0x1411, 0x1412, 0x1413, 0x1414, 0x1415,
    0x140A, 0x140C, 0x140E, 0x13BB, 0x13BE, 0x13BF, 0x13EE, 0x13EB, 0x13EC, 0x13F0, 0x13DA, 0x13DB, 0x13D5, 0x13D6, 0x13DC,
    0x13C6, 0x13CD, 0x13CC, 0x13CB, 0x13C7, 0x1DB9, 0x1C04, 0x1C0C, 0x1C02, 0x1C00, 0x1C08, 0x1C06, 0x1C0A
]

SELL_ITEMS = [
    0x1B72, 0x13DB, 0x13D5, 0x13DA, 0x1B7B, 0x1DB9, 0x13BB, 0x1B79, 0x13EB, 0x1B7A, 0x13F0, 0x1C02, 0x1C0C,
    0x13EC, 0x1B73, 0x13DC, 0x13BE, 0x13EE, 0x13D6, 0x13BF
]

TARGET_ITEM_IDS = set(WEPS + ARMOR + SELL_ITEMS)

BEETLE_SERIAL = 0x000B8CE4
BEETLE_PACK_SERIAL = 1094876701  # 0x413FCE9D
MAX_BEETLE_ITEMS = 125


def ensure_dismounted():
    """Dismounts player if riding a mount."""
    if Player.Mount:
        Mobiles.UseMobile(Player.Serial)
        Misc.Pause(600)


def mount_beetle():
    """Mounts the beetle if player is not currently mounted."""
    if not Player.Mount:
        beetle = Mobiles.FindBySerial(BEETLE_SERIAL)
        if beetle:
            Mobiles.UseMobile(BEETLE_SERIAL)
            Misc.Pause(600)


def get_beetle_pack():
    """Dismounts, finds beetle, and ensures pack is accessible."""
    ensure_dismounted()

    beetle = Mobiles.FindBySerial(BEETLE_SERIAL)
    if not beetle:
        Player.HeadMessage(33, "Beetle not found!")
        return None

    pack = Items.FindBySerial(BEETLE_PACK_SERIAL)
    if not pack:
        Mobiles.UseMobile(BEETLE_SERIAL)
        Misc.Pause(800)
        pack = Items.FindBySerial(BEETLE_PACK_SERIAL)

    return pack


def transfer_items():
    beetle_pack = get_beetle_pack()
    if not beetle_pack:
        return

    moved_count = 0

    for bag_id in SELL_BAG_CANDIDATES:
        bag = Items.FindBySerial(bag_id)
        
        if not bag:
            continue

        Items.UseItem(bag)
        Misc.Pause(600)

        for item in list(bag.Contains):
            beetle_pack = Items.FindBySerial(BEETLE_PACK_SERIAL)
            current_beetle_count = len(beetle_pack.Contains) if beetle_pack else 0

            if current_beetle_count >= MAX_BEETLE_ITEMS:
                Player.HeadMessage(33, f"Beetle Full! ({current_beetle_count}/{MAX_BEETLE_ITEMS} items). Remounting...")
                mount_beetle()
                return

            if item.ItemID in TARGET_ITEM_IDS:
                Items.Move(item, BEETLE_PACK_SERIAL, 0)
                moved_count += 1
                Misc.Pause(650)

    Player.HeadMessage(63, f"Transfer Complete! Moved {moved_count} items. Remounting...")
    mount_beetle()


# Execute script
transfer_items()