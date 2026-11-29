import time

# --- CONFIGURATION ---
BEETLE_SERIAL = 0x000B8CE4
BEETLE_PACK_SERIAL = 1094876701  # 0x413FCE9D
GOLD_ITEM_ID = 0x0EED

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


def select_sell_bag():
    """Prompts player to select target sell bag in their backpack."""
    Player.HeadMessage(63, "Select your Sell Bag...")
    bag_serial = Target.PromptTarget("Select Sell Bag")
    
    if bag_serial <= 0:
        Player.HeadMessage(33, "Selection canceled. Aborting script.")
        return None
        
    bag = Items.FindBySerial(bag_serial)
    if not bag:
        Player.HeadMessage(33, "Invalid bag selected. Aborting script.")
        return None
        
    # Open target bag to ensure container contents are cached
    Items.UseItem(bag)
    Misc.Pause(600)
    return bag_serial


def ensure_dismounted():
    """Dismounts player if riding a mount."""
    if Player.Mount:
        Mobiles.UseMobile(Player.Serial)
        Misc.Pause(600)


def setup_vendor_agent():
    """Enables Sell List agent directly."""
    try:
        Vendor.EnableSell()
        Player.HeadMessage(63, "Vendor Sell Agent Enabled.")
    except Exception:
        try:
            Vendor.SellEnable()
            Player.HeadMessage(63, "Vendor Sell Agent Enabled.")
        except Exception as e:
            Player.HeadMessage(33, f"Could not toggle sell status via API: {e}")


def get_beetle_pack():
    """Dismounts, finds beetle, and opens beetle pack."""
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


def move_gold_to_beetle():
    """Finds gold in player backpack and moves it to the beetle."""
    for item in list(Player.Backpack.Contains):
        if item.ItemID == GOLD_ITEM_ID:
            Items.Move(item, BEETLE_PACK_SERIAL, 0)
            Misc.Pause(650)


def perform_vendor_sell():
    """Triggers vendor sell command and moves received gold to beetle."""
    Player.ChatSay("Vendor sell")
    Misc.Pause(1000)
    move_gold_to_beetle()


def sell_from_beetle():
    sell_bag_serial = select_sell_bag()
    if not sell_bag_serial:
        return

    setup_vendor_agent()
    
    beetle_pack = get_beetle_pack()
    if not beetle_pack:
        return

    weight_safety_limit = Player.MaxWeight - 15

    while True:
        beetle_pack = Items.FindBySerial(BEETLE_PACK_SERIAL)
        if not beetle_pack or len(beetle_pack.Contains) == 0:
            Player.HeadMessage(63, "Beetle backpack is empty!")
            break

        items_moved_this_round = 0

        for item in list(beetle_pack.Contains):
            if item.ItemID in TARGET_ITEM_IDS:
                if Player.Weight >= weight_safety_limit:
                    Player.HeadMessage(33, "Player Weight Limit Reached! Selling items...")
                    perform_vendor_sell()

                # Move item directly into the selected sell bag
                Items.Move(item, sell_bag_serial, 0)
                items_moved_this_round += 1
                Misc.Pause(650)

        if items_moved_this_round == 0:
            break

    # Final sale for remaining items in sell bag / backpack
    perform_vendor_sell()
    Player.HeadMessage(63, "Sell cycle complete!")


# Execute script
sell_from_beetle()