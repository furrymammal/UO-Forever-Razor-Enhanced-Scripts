from System.Collections.Generic import List
from System import Int32, Byte
import sys
import time
# ============================
# CONFIG
# ============================

TREASURE_CHEST_ID = 0x0E40
BAG_ID            = 0x0E76
PORTAL_FOCUS_ID   = 0x0F21
RELIC_ID          = 0x2AA2
GOLD_ID           = 0x0EED

LOCKPICK_ID       = 0x14FC
BEETLE_SERIAL     = 0x000B8CE4

SORT_RANGE        = 3
MONSTER_RANGE     = 10
RUN_AWAY_DISTANCE = 100

DELAY             = 600

ARMOR_IDS    = [0x13BB, 0x13BE, 0x13BF, 0x1410, 0x1411, 0x1412, 0x1413, 0x1414, 0x1415]
WEAPON_IDS   = [0x0F5E, 0x0F5C, 0x13B9, 0x13B6, 0x13B4, 0x13B2, 0x143B, 0x143D, 0x143E]
CLOTHING_IDS = [0x1515, 0x1516, 0x1517, 0x1518, 0x1EFD, 0x1EFF]

RECALL_SCROLL_ID = 0x1F4C
EV_SCROLL_ID     = 0x1F5E
SPELL_SCROLL_IDS = list(range(0x1F2D, 0x1F7D))

# ============================
# UTILITY
# ============================

def wait_until_unfrozen(timeout=5.0):
    start = time.time()
    while Player.Frozen:
        Misc.Pause(100)
        if time.time() - start > timeout:
            break



def distance_to(item):
    return Misc.Distance(Player.Position.X, Player.Position.Y, item.Position.X, item.Position.Y)

def path_to_item(item):
    wait_until_unfrozen()
    Player.PathFindTo(item.Position.X, item.Position.Y, item.Position.Z)

def path_to_xy(x, y, z):
    wait_until_unfrozen()
    Player.PathFindTo(x, y, z)

# ============================
# SAFE HOSTILE DETECTION
# ============================

def get_hostile_in_range(radius):
    f = Mobiles.Filter()
    f.Enabled = True
    f.RangeMin = -1
    f.RangeMax = radius
    f.CheckLineOfSight = False
    f.IsGhost = False

    mobs = Mobiles.ApplyFilter(f)

    for mob in mobs:

        if mob.Serial == Player.Serial:
            continue

        if mob.Serial == BEETLE_SERIAL:
            continue

        try:
            if mob.ControlSlots > 0:
                continue
        except:
            pass

        if mob.Body in [0x0190, 0x0191]:
            continue

        try:
            if mob.Title is not None and len(mob.Title) > 0:
                continue
        except:
            pass

        if mob.Body < 200:
            continue

        if mob.Notoriety in [1, 2]:
            try:
                if "guardian" not in mob.Name.lower():
                    continue
            except:
                continue

        return mob

    return None

# ============================
# LOCKPICKING
# ============================

def check_weight():
    if Player.Weight >= Player.MaxWeight - 10:
        Player.HeadMessage(33, "Overweight, stopping.")
        sys.exit()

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

    if Journal.Search("yields to your skill"):
        return "unlocked"
    if Journal.Search("not locked"):
        return "unlocked"
    if Journal.Search("This does not appear to be locked."):
        return "unlocked"
    if Journal.Search("does not appear to be locked"):
        return "unlocked"

    if Journal.Search("fail"):
        return "failed"

    return "locked"

def lockpick_chest(chest):
    Player.HeadMessage(65, "Lockpicking chest...")

    while True:
        result = attempt_lockpick_once(chest)

        if result == "unlocked":
            Player.HeadMessage(65, "Chest unlocked.")
            Misc.Pause(800)
            return True

        if result == "failed":
            Misc.Pause(500)
            continue

        if result == "no_lockpicks":
            return False

        Misc.Pause(300)

# ============================
# TELEKINESIS / MOVEMENT
# ============================

def cast_telekinesis_on(chest):
    Player.HeadMessage(65, "Casting Telekinesis...")
    Spells.CastMagery("Telekinesis")
    Target.WaitForTarget(3000, False)
    Target.TargetExecute(chest)
    Misc.Pause(2000)

def step_back_from_chest(chest, tiles):
    wait_until_unfrozen()
    dx = Player.Position.X - chest.Position.X
    dy = Player.Position.Y - chest.Position.Y
    if dx == 0 and dy == 0:
        dx = 1
    mag = max(1, abs(dx) + abs(dy))
    dest_x = Player.Position.X + (dx * tiles // mag)
    dest_y = Player.Position.Y + (dy * tiles // mag)
    path_to_xy(dest_x, dest_y, Player.Position.Z)

def move_away_from_monster(monster, tiles):
    wait_until_unfrozen()
    dx = Player.Position.X - monster.Position.X
    dy = Player.Position.Y - monster.Position.Y
    if dx == 0 and dy == 0:
        dx = 1
    mag = max(1, abs(dx) + abs(dy))
    dest_x = Player.Position.X + (dx * tiles // mag)
    dest_y = Player.Position.Y + (dy * tiles // mag)
    path_to_xy(dest_x, dest_y, Player.Position.Z)

def cure_if_poisoned():
    if Player.Poisoned:
        Spells.CastMagery("Cure")
        Target.WaitForTarget(2000, False)
        Target.TargetExecute(Player.Serial)
        Misc.Pause(2000)

def heal_if_low():
    if Player.Hits < int(Player.HitsMax * 0.9):
        Spells.CastMagery("Greater Heal")
        Target.WaitForTarget(2000, False)
        Target.TargetExecute(Player.Serial)
        Misc.Pause(2000)

def hide_self():
    Player.UseSkill("Hiding")
    Misc.Pause(4000)

# ============================
# BAG HANDLING
# ============================

def drop_bag_near_feet(bag):
    Items.Move(bag, Player.Backpack.Serial, 0)
    Misc.Pause(300)
    Items.DropItemGroundSelf(bag.Serial, 1)
    Misc.Pause(600)

def reacquire_ground_bags():
    Misc.Pause(600)
    f = Items.Filter()
    f.RangeMax = 1
    f.OnGround = True
    ground_items = Items.ApplyFilter(f)
    bags = [it for it in ground_items if it.ItemID == BAG_ID]
    if len(bags) < 2:
        Player.HeadMessage(33, "ERROR: Could not reacquire two bags.")
        sys.exit()
    return bags[0], bags[1]

def find_two_bags():
    bags = [item for item in Player.Backpack.Contains if item.ItemID == BAG_ID]
    if len(bags) >= 2:
        return bags[0], bags[1]

    Misc.Pause(300)
    f = Items.Filter()
    f.RangeMax = 1
    f.OnGround = True
    ground_items = Items.ApplyFilter(f)
    ground_bags = [it for it in ground_items if it.ItemID == BAG_ID]

    if len(ground_bags) < 2:
        Player.HeadMessage(33, "ERROR: Could not find two bags.")
        sys.exit()

    treasure_bag = None
    junk_bag = None

    for bag in ground_bags:
        if bag.Contains:
            for item in bag.Contains:
                if item.ItemID == GOLD_ID:
                    treasure_bag = bag

    for bag in ground_bags:
        if bag != treasure_bag:
            junk_bag = bag

    if treasure_bag is None or junk_bag is None:
        Player.HeadMessage(33, "ERROR: Could not identify treasure/junk bags.")
        sys.exit()

    return treasure_bag, junk_bag

def classify_item(item):
    if item.ItemID == GOLD_ID:
        return "treasure"
    if item.ItemID in ARMOR_IDS or item.ItemID in WEAPON_IDS:
        return "treasure"
    if item.ItemID == RECALL_SCROLL_ID or item.ItemID == EV_SCROLL_ID:
        return "treasure"
    if item.ItemID in CLOTHING_IDS:
        return "junk"
    if item.ItemID in SPELL_SCROLL_IDS:
        if item.ItemID not in [RECALL_SCROLL_ID, EV_SCROLL_ID]:
            return "junk"
    return None

def move_item_to_bag(item, bag):
    Items.Move(item, bag, 0)
    Misc.Pause(DELAY)

def move_treasure_bag_to_beetle(treasure_bag):
    Player.HeadMessage(65, "Loading treasure bag onto beetle...")
    Items.Move(treasure_bag, Player.Backpack.Serial, 0)
    Misc.Pause(DELAY)

    if Player.Mount:
        Mobiles.UseMobile(Player.Serial)
        Misc.Pause(DELAY)

    Items.Move(treasure_bag, BEETLE_SERIAL, 0)
    Misc.Pause(DELAY)

    Mobiles.UseMobile(BEETLE_SERIAL)
    Misc.Pause(DELAY)

    Player.HeadMessage(65, "Treasure secured.")

# ============================
# MAIN
# ============================

Player.HeadMessage(65, "Select the treasure chest.")
chest_serial = Target.PromptTarget("Select treasure chest")
chest = Items.FindBySerial(chest_serial)
if not chest:
    Player.HeadMessage(33, "No chest found.")
    sys.exit()

chest_x = chest.Position.X
chest_y = chest.Position.Y
chest_z = chest.Position.Z

path_to_item(chest)
while True:
    chest = Items.FindBySerial(chest_serial)
    if not chest:
        Player.HeadMessage(33, "Chest disappeared.")
        sys.exit()
    if distance_to(chest) <= 1:
        break
    Misc.Pause(300)

if not lockpick_chest(chest):
    Player.HeadMessage(33, "Could not unlock chest.")
    sys.exit()

orig_x = Player.Position.X
orig_y = Player.Position.Y
orig_z = Player.Position.Z

step_back_from_chest(chest, 10)
Misc.Pause(500)
cast_telekinesis_on(chest)
Misc.Pause(500)
path_to_xy(orig_x, orig_y, orig_z)
Misc.Pause(500)

chest = Items.FindBySerial(chest_serial)
if not chest:
    Player.HeadMessage(33, "Chest disappeared after Telekinesis.")
    sys.exit()

if chest.Contains:
    for item in list(chest.Contains):
        if item.ItemID == PORTAL_FOCUS_ID:
            Items.Move(item, Player.Backpack.Serial, 0)
            Misc.Pause(DELAY)
        elif item.ItemID == RELIC_ID:
            Items.Move(item, Player.Backpack.Serial, 0)
            Misc.Pause(DELAY)

bag1, bag2 = find_two_bags()
drop_bag_near_feet(bag1)
drop_bag_near_feet(bag2)

treasure_bag, junk_bag = reacquire_ground_bags()

# ============================
# SORTING LOOP
# ============================

while True:
    chest = Items.FindBySerial(chest_serial)

    if distance_to(chest) <= 1:
        for i in range(3):
            Misc.Pause(300)
            chest = Items.FindBySerial(chest_serial)

        if not chest:
            move_treasure_bag_to_beetle(treasure_bag)
            break

        if chest.Contains is None:
            continue

        if len(chest.Contains) == 0:
            move_treasure_bag_to_beetle(treasure_bag)
            break

    if distance_to(chest) > SORT_RANGE:
        while True:
            chest = Items.FindBySerial(chest_serial)
            if not chest:
                move_treasure_bag_to_beetle(treasure_bag)
                sys.exit()
            if distance_to(chest) <= SORT_RANGE:
                break
            Misc.Pause(500)

    hostile = get_hostile_in_range(MONSTER_RANGE)
    if hostile:
        move_away_from_monster(hostile, RUN_AWAY_DISTANCE)
        hide_self()
        Misc.Pause(8000)
        cure_if_poisoned()
        heal_if_low()
        hide_self()
        Misc.Pause(30000)

        path_to_xy(chest_x, chest_y, chest_z)
        while True:
            chest = Items.FindBySerial(chest_serial)
            if not chest:
                move_treasure_bag_to_beetle(treasure_bag)
                sys.exit()
            if distance_to(chest) <= 2:
                break
            Misc.Pause(500)
        continue

    check_weight()

    if chest.Contains:
        for item in list(chest.Contains):
            cls = classify_item(item)
            if cls == "treasure":
                move_item_to_bag(item, treasure_bag)
            elif cls == "junk":
                move_item_to_bag(item, junk_bag)

    Misc.Pause(DELAY)
