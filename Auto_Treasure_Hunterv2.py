# ============================
# TREASURE CHEST SORTER (FULL MERGED VERSION)
# Unlock → Telekinesis → Sort → Auto-Pause
# ============================

from System.Collections.Generic import List
import sys


# Item IDs
GOLD_ID           = 0x0EED
RECALL_SCROLL_ID  = 0x1F4C
EV_SCROLL_ID      = 0x1F5E

ARMOR_IDS    = [0x13BB, 0x13BE, 0x13BF, 0x1410, 0x1411, 0x1412, 0x1413, 0x1414, 0x1415]
WEAPON_IDS   = [0x0F5E, 0x0F5C, 0x13B9, 0x13B6, 0x13B4, 0x13B2, 0x143B, 0x143D, 0x143E]
CLOTHING_IDS = [0x1515, 0x1516, 0x1517, 0x1518, 0x1EFD, 0x1EFF]
SPELL_SCROLL_IDS = list(range(0x1F2D, 0x1F7D))

LOCKPICK_ID       = 0x14FC
BEETLE_SERIAL     = 0x000B8CE4

DELAY = 600

# ============================
# CLASSIFY ITEMS
# ============================

def classify_item(item):
    # GOLD
    if item.ItemID == GOLD_ID:
        return "treasure"

    # ARMOR / WEAPONS
    if item.ItemID in ARMOR_IDS or item.ItemID in WEAPON_IDS:
        return "treasure"

    # RECALL / EV SCROLLS
    if item.ItemID == RECALL_SCROLL_ID or item.ItemID == EV_SCROLL_ID:
        return "treasure"

    # CLOTHING
    if item.ItemID in CLOTHING_IDS:
        return "junk"

    # GENERIC SPELL SCROLLS
    if item.ItemID in SPELL_SCROLL_IDS:
        return "junk"

    # DEFAULT → treat as treasure (UOForever-safe)
    return "treasure"


# ============================
# MOVE ITEM
# ============================

def move_item_to_bag(item, bag):
    Items.Move(item, bag, 0)
    Misc.Pause(DELAY)


# ============================
# LOCK / UNLOCK LOGIC
# ============================

def get_lockpicks():
    return Items.FindByID(LOCKPICK_ID, -1, Player.Backpack.Serial)


def attempt_lockpick_once(chest):
    Journal.Clear()

    lp = get_lockpicks()
    if not lp:
        Player.HeadMessage(33, "No lockpicks!")
        return "no_lockpicks"

    Items.UseItem(lp)
    Target.WaitForTarget(10000, False)
    Target.TargetExecute(chest)
    Misc.Pause(1200)

    # SUCCESS MESSAGES
    if Journal.Search("yields to your skill"):
        return "unlocked"
    if Journal.Search("not locked"):
        return "unlocked"
    if Journal.Search("This does not appear to be locked"):
        return "unlocked"
    if Journal.Search("does not appear to be locked"):
        return "unlocked"

    # FAIL MESSAGE
    if Journal.Search("fail"):
        return "failed"

    # DEFAULT
    return "locked"

def is_chest_locked(chest):
    Journal.Clear()
    Items.UseItem(chest)
    Misc.Pause(600)

    for _ in range(20):
        if Journal.Search("locked") or Journal.Search("appears to be locked"):
            return True
        if Journal.Search("yields to your skill") or \
           Journal.Search("not locked") or \
           Journal.Search("does not appear to be locked"):
            return False
        Misc.Pause(100)

    return True


def lockpick_chest(chest):
    Player.HeadMessage(65, "Picking lock...")

    while True:
        result = attempt_lockpick_once(chest)

        if result == "unlocked":
            Player.HeadMessage(65, "Chest unlocked.")
            return True

        if result == "no_lockpicks":
            return False

        # failed → try again
        Misc.Pause(500)



# ============================
# TELEKINESIS OPEN
# ============================

def open_with_telekinesis(chest):
    Player.HeadMessage(65, "Casting Telekinesis...")
    Spells.CastMagery("Telekinesis")
    Target.WaitForTarget(2000, True)
    Target.TargetExecute(chest)
    Misc.Pause(800)


# ============================
# DISTANCE + AUTO-PAUSE LOGIC
# ============================

def distance_to_xy(x, y):
    return Misc.Distance(Player.Position.X, Player.Position.Y, x, y)

def wait_until_close(chest):
    Player.HeadMessage(65, "Sorting paused — too far from chest.")
    while distance_to_xy(chest.Position.X, chest.Position.Y) > 5:
        Misc.Pause(300)
    Player.HeadMessage(65, "Resuming sorting...")


# ============================
# MAIN
# ============================
# Record player's starting position before any movement
start_x = Player.Position.X
start_y = Player.Position.Y
start_z = Player.Position.Z

Player.HeadMessage(65, "Select the treasure chest.")
chest_serial = Target.PromptTarget("Select treasure chest")
chest = Items.FindBySerial(chest_serial)
if not chest:
    Player.HeadMessage(33, "Chest not found.")
    sys.exit()

Player.HeadMessage(65, "Select your TREASURE bag.")
treasure_bag_serial = Target.PromptTarget("Select treasure bag")
treasure_bag = Items.FindBySerial(treasure_bag_serial)

Player.HeadMessage(65, "Select your JUNK bag.")
junk_bag_serial = Target.PromptTarget("Select junk bag")
junk_bag = Items.FindBySerial(junk_bag_serial)


# ============================
# UNLOCK + TELEKINESIS OPEN
# ============================

if is_chest_locked(chest):
    lockpick_chest(chest)

# Step back before opening (avoid trap explosion)
Player.PathFindTo(chest.Position.X + 5, chest.Position.Y + 5, chest.Position.Z)
Misc.Pause(1200)

open_with_telekinesis(chest)

# Deep refresh
Items.UseItem(chest_serial)
Misc.Pause(600)
Items.WaitForContents(chest_serial, 3000)
Misc.Pause(600)
chest = Items.FindBySerial(chest_serial)

# ⭐ Return to original position
Player.PathFindTo(start_x, start_y, start_z)
Misc.Pause(800)

Player.HeadMessage(65, "Sorting items...")


# ============================
# SORTING LOOP (AUTO-PAUSE)
# ============================

while True:
    # correctly if timer is not running.
    #if not Misc.ScriptStatus('TM_run_away.py'):
        #Misc.ScriptRun('TM_run_away.py')
    chest = Items.FindBySerial(chest_serial)
    if not chest or not chest.Contains or len(chest.Contains) == 0:
        Player.HeadMessage(65, "All done sorting.")
        break

    # AUTO-PAUSE
    if distance_to_xy(chest.Position.X, chest.Position.Y) > 5:
        wait_until_close(chest)

        # Deep refresh after returning
        Items.UseItem(chest_serial)
        Misc.Pause(600)
        Items.WaitForContents(chest_serial, 3000)
        Misc.Pause(600)
        chest = Items.FindBySerial(chest_serial)

    # SORT ITEMS
    for item in list(chest.Contains):
        cls = classify_item(item)
        if cls == "treasure":
            move_item_to_bag(item, treasure_bag)
        elif cls == "junk":
            move_item_to_bag(item, junk_bag)

    Misc.Pause(DELAY)
