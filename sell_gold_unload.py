
import time

# --- CONFIGURATION ---
BEETLE_SERIAL = 0x000B8CE4
BEETLE_PACK_SERIAL = 1094876701  # 0x413FCE9D
TARGET_CHEST_SERIAL = 0x40CF793F
GOLD_ITEM_ID = 0x0EED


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


def recall_to_house():
    """Casts/says recall command and waits for world load/teleportation."""
    Player.HeadMessage(63, "Recalling to Birch House...")
    Player.ChatSay(690, "[recall Birch House")
    
    # Pause to allow spell cast, exit, and screen fade/teleport to complete
    Misc.Pause(4000)


def walk_to_point():
    """Executes step sequence to move into position."""
    Player.Run("North")
    Misc.Pause(400)
    Player.Run("North")
    Misc.Pause(400)
    Player.Run("North")
    Misc.Pause(400)
    Player.Run("North")
    Misc.Pause(600)


def get_beetle_pack():
    """Dismounts, finds beetle, and ensures pack container is loaded."""
    ensure_dismounted()

    beetle = Mobiles.FindBySerial(BEETLE_SERIAL)
    if not beetle:
        Player.HeadMessage(33, "Beetle not found nearby!")
        return None

    # Retrieve context menu if needed or directly open pack
    Misc.WaitForContext(BEETLE_SERIAL, 2000)
    Misc.ContextReply(BEETLE_SERIAL, 10)  # Context reply 10 opens beetle pack
    Misc.Pause(800)

    pack = Items.FindBySerial(BEETLE_PACK_SERIAL)
    return pack


def move_player_gold_to_beetle():
    """Moves any gold in player backpack to the beetle pack."""
    for item in list(Player.Backpack.Contains):
        if item.ItemID == GOLD_ITEM_ID:
            Items.Move(item, BEETLE_PACK_SERIAL, 0)
            Misc.Pause(650)


def dump_beetle_gold_to_chest():
    """Transfers all gold from beetle backpack into target house chest."""
    chest = Items.FindBySerial(TARGET_CHEST_SERIAL)
    if not chest:
        Player.HeadMessage(33, "Target Chest not found!")
        return

    # Ensure chest container contents are loaded
    Items.UseItem(chest)
    Misc.Pause(600)

    beetle_pack = Items.FindBySerial(BEETLE_PACK_SERIAL)
    if not beetle_pack:
        Player.HeadMessage(33, "Beetle pack unavailable!")
        return

    moved_count = 0
    for item in list(beetle_pack.Contains):
        if item.ItemID == GOLD_ITEM_ID:
            Items.Move(item, TARGET_CHEST_SERIAL, 0)
            moved_count += 1
            Misc.Pause(650)

    Player.HeadMessage(63, f"Dumped gold piles to chest ({moved_count} stacks).")


def run_deposit_routine():
    # Step 1: Teleport
    recall_to_house()

    # Step 2: Walk to point
    walk_to_point()

    # Step 3: Open/Verify Beetle
    beetle_pack = get_beetle_pack()
    if not beetle_pack:
        return

    # Step 4: Transfer gold from player backpack to beetle
    move_player_gold_to_beetle()

    # Step 5: Transfer all gold from beetle to house chest
    dump_beetle_gold_to_chest()

    # Step 6: Remount beetle
    mount_beetle()
    Player.HeadMessage(63, "Gold Deposit Complete & Remounted!")


# Execute script
run_deposit_routine()