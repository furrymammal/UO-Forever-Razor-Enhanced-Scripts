# Chest watcher script that opens chests and processes them.
# Modified version of ItemID script by MatsaMilla v2 (Unified + Watcher Integrated)
# Refactored & Bugs Fixed + Auto ID Wand Handler, Loot Sorter, Nested Containers & Telekinesis Trap Safe-Open

from System.Collections.Generic import List
from System import Int32
import sys
import winsound

#**********************************************************
# CONFIG
#**********************************************************

toolTipsOn = True
sortScrolls = True
keeplvl8Scrolls = True
tossJunk = True

sound = r"D:\Program Files\CUO Launcher\ClassicUO\Data\Plugins\Razor-Enhanced\Sounds\pssst.wav"
dragTime = 800

# Max distance (in tiles) to interact with ground chests
MAX_CHEST_RANGE = 2

# Lockpicking & Telekinesis Safe Coordinates
MIN_LOCKPICKING_SKILL = 90.0
SAFE_TK_X = 1004
SAFE_TK_Y = 330

TK_FAIL_MESSAGES = [
    "fizzles",
    "insufficient mana",
    "more reagents",
    "cannot be seen",
    "out of range",
    "does not seem to work",
    "recovering"
]

#**********************************************************
# CHESTS & CONTAINERS
#**********************************************************

regChest = 0x44BC0C51
netChest = 0x44BC0C51
goldChest = 0x40CF793F
gemChest = 0x40CF793F
lvl8bag = 0x40AC4DB7
scrollChest = 0x40AC4DB7
goodChest = 0x410AD587
wandChest = 0x4252115D     # Chest containing ID wands
specialChest = 0x41854065  # Chest for maps, recipe scrolls, and title scrolls

sellBag = 0x4488B624
# Candidates for sell bags (Serials / IDs)
SELL_BAG_CANDIDATES = [0x4C6950BB, 0x0ABB, 0x435188D1, 0x4A836C38]
fullSellBags = set()

scrollBags = [
    0x40AC4DB7, 0x40AC4DB7, 0x40AC4DB7, 0x40AC4DB7,
    0x40AC4DB7, 0x40AC4DB7, 0x40AC4DB7, 0x40AC4DB7
]

WATCH_CHESTS = [0x429BF3CB, 0x406E1B7C]
CHECK_INTERVAL = 5000
TARGET_CONTAINER_IDS = [
    0x0E40, 0x0E76, 0x0E41, 0x0E7C, 0x09AB, 0x0E3C, 0x0E3D,
    0x0E75, 0x0E7D, 0x09AA, 0x09A9, 0x0E7E
]

#**********************************************************
# CONSTANTS & LISTS
#**********************************************************

msgColor = 45
stopWeight = 380

loot = [0x2260]
perk = [0x2DD5, 0x1F18, 0x2DA3, 0x166E, 0x26BB, 0x139B]
gold = [0x0EED]
gems = [0x0F16, 0x0F15, 0x0F19, 0x0F25, 0x0F21, 0x0F10, 0x0F26, 0x0F2D, 0x0F13, 0x1F4C]
wands = [0x0DF5, 0x0DF3, 0x0DF4, 0x0DF2]
regs = [0x0F7A, 0x0F7B, 0x0F86, 0x0F84, 0x0F85, 0x0F88, 0x0F8D, 0x0F8C]
net = [0x0DCA]

maps = [0x14EC, 0x14ED, 0x14EE, 0x14EF]
specialScrollGraphics = [0x2831, 0x14F0, 0x0EF3, 0x0E34]

boneArmor = [0x1450, 0x1F0B, 0x1452, 0x144F, 0x1451, 0x144E]

weps = [
    0x0F62, 0x1403, 0x0E87, 0x1405, 0x1401, 0x0F52, 0x13B0, 0x0DF0, 0x1439, 0x1407, 0x0E89, 0x143D, 0x13B4, 0x0E81, 0x13F8,
    0x0F5C, 0x143B, 0x13B9, 0x0F61, 0x1441, 0x13B6, 0x0EC4, 0x13F6, 0x0F5E, 0x13FF, 0x0EC3, 0x0F43, 0x0F45, 0x0F4D, 0x0F4B, 0x143E,
    0x13FB, 0x1443, 0x0F47, 0x0F49, 0x0E85, 0x0E86, 0x13FD, 0x0F50, 0x13B2
]

armor = [
    0x1B72, 0x1B73, 0x1B7B, 0x1B74, 0x1B79, 0x1B7A, 0x1B76, 0x1408, 0x1410, 0x1411, 0x1412, 0x1413, 0x1414, 0x1415,
    0x140A, 0x140C, 0x140E, 0x13BB, 0x13BE, 0x13BF, 0x13EE, 0x13EB, 0x13EC, 0x13F0, 0x13DA, 0x13DB, 0x13D5, 0x13D6, 0x13DC,
    0x13C6, 0x13CD, 0x13CC, 0x13CB, 0x13C7, 0x1DB9, 0x1C04, 0x1C0C, 0x1C02, 0x1C00, 0x1C08, 0x1C06, 0x1C0A
]

sellItems = [
    0x1B72, 0x13DB, 0x13D5, 0x13DA, 0x1B7B, 0x1DB9, 0x13BB, 0x1B79, 0x13EB, 0x1B7A, 0x13F0, 0x1C02, 0x1C0C,
    0x13EC, 0x1B73, 0x13DC, 0x13BE, 0x13EE, 0x13D6, 0x13BF
]

trash = [
    0x171C, 0x1717, 0x1718, 0x1544, 0x1540, 0x1713, 0x1715, 0x1714, 0x1716, 0x1719, 0x171A, 0x171B,
    0x2306, 0x13F6, 0xEC4, 0x0E81, 0x0E86, 0x0F43, 0x1405
]

keepArmorMods = ['Invulnerability', 'Exceptional']
keepArmorHPMods = ['Indestructible', 'Fortified', 'Massive']
keepWepDmgMods = ['Power', 'Vanquishing']
keepWepAccuracyMods = ['Supremely Accurate', 'Exceedingly Accurate']
keepProps = ['Vanquishing']

lvl1Scrolls = [0x1F2E, 0x1F2F, 0x1F30, 0x1F31, 0x1F32, 0x1F33, 0x1F2D, 0x1F34]
lvl2Scrolls = [0x1F35, 0x1F36, 0x1F37, 0x1F38, 0x1F39, 0x1F3A, 0x1F3B, 0x1F3C]
lvl3Scrolls = [0x1F3D, 0x1F3E, 0x1F3F, 0x1F40, 0x1F41, 0x1F42, 0x1F43, 0x1F44]
lvl4Scrolls = [0x1F45, 0x1F46, 0x1F47, 0x1F48, 0x1F49, 0x1F4A, 0x1F4B, 0x1F4C]
lvl5Scrolls = [0x1F4D, 0x1F4E, 0x1F4F, 0x1F50, 0x1F51, 0x1F52, 0x1F53, 0x1F54]
lvl6Scrolls = [0x1F55, 0x1F56, 0x1F57, 0x1F58, 0x1F59, 0x1F5A, 0x1F5B, 0x1F5C]
lvl7Scrolls = [0x1F5D, 0x1F5E, 0x1F5F, 0x1F60, 0x1F61, 0x1F62, 0x1F63, 0x1F64]
lvl8Scrolls = [0x1F65, 0x1F66, 0x1F67, 0x1F68, 0x1F69, 0x1F6A, 0x1F6B, 0x1F6C]

processedContainers = set()

#**********************************************************
# ID WAND & SPECIAL ITEM HANDLERS
#**********************************************************

def getEquippedWand():
    """Checks both hands and returns the equipped ID wand item if present."""
    for layer in ['RightHand', 'LeftHand']:
        item = Player.GetItemOnLayer(layer)
        if item and item.ItemID in wands and isIdentificationWand(item):
            return item
    return None

def clearHandsForWand():
    """Unequips any item currently held in RightHand or LeftHand (unless it is already an ID wand)."""
    for layer in ['RightHand', 'LeftHand']:
        item = Player.GetItemOnLayer(layer)
        if item:
            if item.ItemID in wands and isIdentificationWand(item):
                continue
            Player.HeadMessage(65, f"Clearing {layer} before equipping ID wand...")
            Items.Move(item.Serial, Player.Backpack.Serial, 0)
            Misc.Pause(dragTime)

def isIdentificationWand(item):
    """Checks item properties to ensure it is an Identification wand."""
    Items.WaitForProps(item, 1500)
    props = Items.GetPropStringList(item)
    return any('identification' in p.lower() for p in props)

def isSpecialScrollOrMap(item):
    """Returns True if the item is a treasure map, recipe scroll, or title scroll."""
    if item.ItemID in maps:
        return True
    if item.ItemID in specialScrollGraphics:
        Items.WaitForProps(item, 1500)
        props = Items.GetPropStringList(item)
        return any('recipe' in p.lower() or 'title' in p.lower() for p in props)
    return False

def getOrEquipIdWand():
    """Clears hands if needed, finds an ID wand (equipped, in backpack, or in wandChest), and equips it."""
    equipped = getEquippedWand()
    if equipped:
        return equipped

    clearHandsForWand()

    for item in Player.Backpack.Contains:
        if item.ItemID in wands and isIdentificationWand(item):
            Player.EquipItem(item)
            Misc.Pause(dragTime)
            return getEquippedWand()

    chest = Items.FindBySerial(wandChest)
    if not chest:
        Player.HeadMessage(33, f"ID Wand chest {hex(wandChest)} not found!")
        return None

    Items.UseItem(chest)
    Misc.Pause(dragTime)

    chest = Items.FindBySerial(wandChest)
    if chest and chest.Contains:
        for item in list(chest.Contains):
            if item.ItemID in wands and isIdentificationWand(item):
                Player.HeadMessage(65, "Grabbing new ID wand from chest...")
                Player.EquipItem(item)
                Misc.Pause(dragTime)
                
                equipped = getEquippedWand()
                if not equipped:
                    Items.Move(item.Serial, Player.Backpack.Serial, 0)
                    Misc.Pause(dragTime)
                    Player.EquipItem(item)
                    Misc.Pause(dragTime)
                    equipped = getEquippedWand()
                return equipped

    Player.HeadMessage(33, "No Identification wands left in chest!")
    return None

def returnIdWand():
    """Un-equips any active ID wand and places it back into wandChest."""
    wand = getEquippedWand()
    if not wand:
        for item in Player.Backpack.Contains:
            if item.ItemID in wands and isIdentificationWand(item):
                wand = item
                break

    if wand:
        Player.HeadMessage(65, "Returning ID wand to chest...")
        Items.Move(wand.Serial, wandChest, 0)
        Misc.Pause(dragTime)

#**********************************************************
# UTILITY FUNCTIONS
#**********************************************************

def getSellBag():
    """Finds the first available sell bag that is not yet marked full."""
    for candidate in SELL_BAG_CANDIDATES:
        if candidate in fullSellBags:
            continue
            
        item = Items.FindBySerial(candidate)
        if item:
            return item.Serial

    backpackItems = Items.FindByID(0x0ABB, -1, Player.Backpack.Serial)
    if backpackItems and backpackItems.Serial not in fullSellBags:
        return backpackItems.Serial

    Player.HeadMessage(33, 'ALL SELL BAGS ARE FULL! Defaulting to Backpack.')
    return Player.Backpack.Serial

def moveToSellBag(item):
    """Moves an item to the active sell bag. Switches bags if 'container cannot hold more items' is detected."""
    worldSave()
    destination = getSellBag()
    
    Journal.Clear()
    Items.Move(item, destination, 0)
    Misc.Pause(dragTime)

    if Journal.SearchByType("That container cannot hold more items.", "System") or \
       Journal.Search("That container cannot hold more items."):
        
        Player.HeadMessage(33, f"Sell bag {hex(destination)} is full! Switching bags...")
        fullSellBags.add(destination)
        
        nextBag = getSellBag()
        if nextBag != destination:
            Items.Move(item, nextBag, 0)
            Misc.Pause(dragTime)

def getTrashCan():
    trashBarrelFilter = Items.Filter()
    trashBarrelFilter.OnGround = 1
    trashBarrelFilter.Movable = False
    trashBarrelFilter.RangeMin = 0
    trashBarrelFilter.RangeMax = 2
    trashBarrelFilter.Graphics = List[Int32]([0x0E77])
    trashBarrelFilter.Hues = List[Int32]([0x03B2])
    cans = Items.ApplyFilter(trashBarrelFilter)
    if cans:
        return cans[0]
    return None

def worldSave():
    if Journal.SearchByType('The world is saving, please wait.', 'Regular'):
        Misc.SendMessage('Pausing for world save', 33)
        while not Journal.SearchByType('World save complete.', 'Regular'):
            Misc.Pause(1000)
        Misc.SendMessage('Continuing', 33)
        Journal.Clear()

def checkWeight():
    if Player.Weight >= stopWeight:
        Player.HeadMessage(msgColor, 'Weight capacity reached!')
        try:
            winsound.PlaySound(sound, winsound.SND_ALIAS)
        except:
            pass
        sys.exit()

def scrollSorter(item, destination):
    trashCan = getTrashCan()
    if sortScrolls:
        Items.Move(item, destination, 0)
        Misc.Pause(dragTime)
    elif tossJunk and trashCan:
        Items.Move(item, trashCan, 0)
        Misc.Pause(dragTime)

def idTarget():
    worldSave()
    if Player.GetSkillValue('Item ID') < 80.0:
        wand = getOrEquipIdWand()
        if wand:
            Items.UseItem(wand)
            Misc.Pause(150)
            if not Target.HasTarget():
                Misc.Pause(1000)
            return True
        else:
            Player.HeadMessage(33, "Falling back to Item ID skill (no wands available).")

    Player.UseSkill('Item ID')
    Misc.Pause(100)
    if not Target.HasTarget():
        Misc.Pause(1000)
    return True

#**********************************************************
# LOCK, MOVEMENT & TELEKINESIS HANDLERS
#**********************************************************

def isLocked(container):
    Journal.Clear()
    Items.UseItem(container.Serial)
    Misc.Pause(dragTime + 200)
    if Journal.Search("locked") or Journal.Search("appears to be locked") or Journal.Search("cannot be unlocked"):
        return True
    return False

def lockpickchest(chest):
    if Player.GetSkillValue('Lockpicking') <= MIN_LOCKPICKING_SKILL:
        Player.HeadMessage(33, f"Lockpicking must be above {MIN_LOCKPICKING_SKILL}!")
        return False

    lockpicks = Items.FindByID(0x14FC, -1, Player.Backpack.Serial)
    if not lockpicks:
        Player.HeadMessage(33, 'You have no lockpicks!')
        return False

    Player.HeadMessage(44, 'Unlocking chest...')
    
    while True:
        worldSave()
        Journal.Clear()
        Items.UseItem(lockpicks)
        Target.WaitForTarget(2000, True)
        Target.TargetExecute(chest.Serial)
        Misc.Pause(2500)

        if Journal.SearchByName('The lock quickly yields to your skill.', '') or \
           Journal.SearchByType('This does not appear to be locked.', 'Regular'):
            return True

        lockpicks = Items.FindByID(0x14FC, -1, Player.Backpack.Serial)
        if not lockpicks:
            Player.HeadMessage(33, 'Ran out of lockpicks!')
            return False

def walkToPosition(target_x, target_y, target_z, max_attempts=35):
    """Steps toward (target_x, target_y) using Razor Enhanced directional walks."""
    for _ in range(max_attempts):
        dx = target_x - Player.Position.X
        dy = target_y - Player.Position.Y
        if dx == 0 and dy == 0:
            return True

        if dx > 0 and dy > 0:
            direction = "Down"
        elif dx > 0 and dy < 0:
            direction = "Right"
        elif dx < 0 and dy > 0:
            direction = "Left"
        elif dx < 0 and dy < 0:
            direction = "Up"
        elif dx > 0:
            direction = "East"
        elif dx < 0:
            direction = "West"
        elif dy > 0:
            direction = "South"
        else:
            direction = "North"

        Player.Walk(direction)
        Misc.Pause(250)

    return (Player.Position.X == target_x and Player.Position.Y == target_y)

def reopenWatchChests(extra_serial=None):
    """Re-opens all watch chests (and optional parent container) so client regains focus/contents."""
    to_open = list(WATCH_CHESTS)
    if extra_serial and extra_serial not in to_open and extra_serial != Player.Backpack.Serial:
        to_open.append(extra_serial)

    for chest_serial in to_open:
        chest = Items.FindBySerial(chest_serial)
        if chest:
            if not chest.OnGround or Player.DistanceTo(chest) <= MAX_CHEST_RANGE:
                Items.UseItem(chest)
                Misc.Pause(dragTime)

def isTileClearForDrop(target_x, target_y):
    """Checks that no other container or trash bin exists at (target_x, target_y)."""
    groundFilter = Items.Filter()
    groundFilter.OnGround = 1
    groundFilter.RangeMin = 0
    groundFilter.RangeMax = 2
    groundItems = Items.ApplyFilter(groundFilter)

    for item in groundItems:
        if item.Position.X == target_x and item.Position.Y == target_y:
            if item.ItemID == 0x0E77 or item.ItemID in TARGET_CONTAINER_IDS or item.IsContainer:
                return False
    return True

def returnContainerToOrigin(container_serial, orig_x, orig_y, orig_z, orig_parent):
    """Walks back to (orig_x, orig_y), re-opens watch chests, and returns the container to orig_parent."""
    Player.HeadMessage(65, "Returning to original location...")
    walkToPosition(orig_x, orig_y, orig_z)
    Misc.Pause(500)

    Player.HeadMessage(65, "Re-opening watch chests...")
    reopenWatchChests(orig_parent)

    if orig_parent and orig_parent != 0:
        Items.Move(container_serial, orig_parent, 0)
        Misc.Pause(dragTime)

def disarmWithTelekinesis(container):
    """Drops container on a clear tile, moves to (1004, 330), casts Telekinesis, and returns container.
    If Telekinesis fails, puts the container back and adds it to processedContainers so it won't kill the player."""
    orig_x = Player.Position.X
    orig_y = Player.Position.Y
    orig_z = Player.Position.Z

    refreshed = Items.FindBySerial(container.Serial)
    if not refreshed:
        return False

    orig_parent = refreshed.Container

    if orig_parent != Player.Backpack.Serial:
        Player.HeadMessage(65, "Moving container to backpack before dropping...")
        Items.Move(refreshed.Serial, Player.Backpack.Serial, 0)
        Misc.Pause(dragTime)
        refreshed = Items.FindBySerial(container.Serial)

    # Prefer placing to the left of player (West: x - 1), with clear adjacent fallbacks
    candidate_offsets = [
        (-1, 0), (-2, 0), (-1, -1), (-1, 1),
        (0, -1), (0, 1), (1, 0)
    ]

    dropped = False
    for dx, dy in candidate_offsets:
        drop_x = orig_x + dx
        drop_y = orig_y + dy

        if not isTileClearForDrop(drop_x, drop_y):
            continue

        Player.HeadMessage(65, f"Dropping container at ({drop_x}, {drop_y}) for Telekinesis...")
        Items.MoveOnGround(refreshed.Serial, 0, drop_x, drop_y, orig_z)
        Misc.Pause(1000)

        refreshed = Items.FindBySerial(container.Serial)
        if refreshed and refreshed.OnGround:
            dropped = True
            break

    if not dropped:
        Player.HeadMessage(33, "No clear tile to drop container on ground! Returning & ignoring.")
        returnContainerToOrigin(container.Serial, orig_x, orig_y, orig_z, orig_parent)
        processedContainers.add(container.Serial)
        return False

    Player.HeadMessage(65, f"Moving to safe Telekinesis spot ({SAFE_TK_X}, {SAFE_TK_Y})...")
    reached_safe_spot = walkToPosition(SAFE_TK_X, SAFE_TK_Y, orig_z)
    if not reached_safe_spot:
        Player.HeadMessage(33, f"Could not reach ({SAFE_TK_X}, {SAFE_TK_Y})! Returning & ignoring container.")
        returnContainerToOrigin(container.Serial, orig_x, orig_y, orig_z, orig_parent)
        processedContainers.add(container.Serial)
        return False

    Player.HeadMessage(65, "Casting Telekinesis...")
    worldSave()
    Journal.Clear()
    Spells.CastMagery("Telekinesis")
    Target.WaitForTarget(3000, False)

    tk_failed = False
    if not Target.HasTarget():
        tk_failed = True
    else:
        Target.TargetExecute(refreshed.Serial)
        Misc.Pause(1500)

        # Check journal for fizzles, insufficient mana/regs, out of range, or LOS block
        for fail_msg in TK_FAIL_MESSAGES:
            if Journal.Search(fail_msg):
                tk_failed = True
                break

    if tk_failed:
        Player.HeadMessage(33, "Telekinesis failed! Placing container back and ignoring to avoid explosion.")
        returnContainerToOrigin(container.Serial, orig_x, orig_y, orig_z, orig_parent)
        processedContainers.add(container.Serial)
        return False

    # Telekinesis succeeded -> return to origin and place container back into parent before opening
    returnContainerToOrigin(container.Serial, orig_x, orig_y, orig_z, orig_parent)
    return True

#**********************************************************
# ITEM ORGANIZER & IDENTIFIER
#**********************************************************

def organizeItems(containerSerial):
    trashCan = getTrashCan()
    idContainer = Items.FindBySerial(containerSerial)
    if not idContainer:
        return

    itemList = list(idContainer.Contains)

    for i in itemList:
        worldSave()
        item_id = i.ItemID

        if isSpecialScrollOrMap(i):
            Player.HeadMessage(65, "Moving map/recipe/title scroll...")
            Items.Move(i, specialChest, 0)
            Misc.Pause(dragTime)
        elif item_id in loot or item_id in perk:
            Items.Move(i, Player.Backpack.Serial, 0)
            Misc.Pause(dragTime)
        elif item_id in gold:
            Items.Move(i, goldChest, 0)
            Misc.Pause(dragTime)
        elif item_id in regs:
            Items.Move(i, regChest, 0)
            Misc.Pause(dragTime)
        elif item_id in gems:
            Items.Move(i, gemChest, 0)
            Misc.Pause(dragTime)
        elif item_id in net:
            Items.Move(i, netChest, 0)
            Misc.Pause(dragTime)
        elif item_id in wands and isIdentificationWand(i):
            Player.HeadMessage(65, "Moving found ID wand to wand chest...")
            Items.Move(i, wandChest, 0)
            Misc.Pause(dragTime)
        elif item_id in lvl8Scrolls and keeplvl8Scrolls and not sortScrolls:
            Items.Move(i, scrollBags[7], 0)
            Misc.Pause(dragTime)
        elif item_id in lvl1Scrolls:
            scrollSorter(i, scrollBags[0])
        elif item_id in lvl2Scrolls:
            scrollSorter(i, scrollBags[1])
        elif item_id in lvl3Scrolls:
            scrollSorter(i, scrollBags[2])
        elif item_id in lvl4Scrolls:
            scrollSorter(i, scrollBags[3])
        elif item_id in lvl5Scrolls:
            scrollSorter(i, scrollBags[4])
        elif item_id in lvl6Scrolls:
            scrollSorter(i, scrollBags[5])
        elif item_id in lvl7Scrolls:
            scrollSorter(i, scrollBags[6])
        elif item_id in lvl8Scrolls:
            scrollSorter(i, scrollBags[7])
        elif item_id in trash and tossJunk and trashCan:
            Items.Move(i, trashCan, 0)
            Misc.Pause(dragTime)

def idStuffToolTips(containerSerial, armor_type):
    trashCan = getTrashCan()
    idContainer = Items.FindBySerial(containerSerial)
    if not idContainer:
        return

    if armor_type == 'weps':
        idItems = weps
        tier1 = keepWepDmgMods
        tier2 = keepWepAccuracyMods
        usesSellBag = True
    elif armor_type == 'armor':
        idItems = armor
        tier1 = keepArmorMods
        tier2 = keepArmorHPMods
        usesSellBag = True
    elif armor_type == 'bone':
        idItems = boneArmor
        tier1 = keepArmorMods
        tier2 = ['Indestructible']
        usesSellBag = False

    itemList = list(idContainer.Contains)
    for i in itemList:
        worldSave()
        if i.ItemID in idItems:
            checkWeight()
            Journal.Clear()
            idTarget()
            Target.WaitForTarget(1500)
            Target.TargetExecute(i.Serial)
            Misc.Pause(dragTime)
            Items.WaitForProps(i, 2000)
            props = Items.GetPropStringList(i)

            if any(elem in keepProps for elem in props):
                Items.Move(i, goodChest, 0)
                Misc.Pause(dragTime)
            elif any(elem in tier1 for elem in props):
                if i.ItemID in sellItems:
                    if usesSellBag:
                        moveToSellBag(i)
                    else:
                        Items.Move(i, trashCan if trashCan else getSellBag(), 0)
                        Misc.Pause(dragTime)
                elif any(elem in tier2 for elem in props):
                    Items.Move(i, goodChest, 0)
                    Misc.Pause(dragTime)
                else:
                    if usesSellBag:
                        moveToSellBag(i)
                    else:
                        Items.Move(i, trashCan if trashCan else getSellBag(), 0)
                        Misc.Pause(dragTime)
            else:
                if usesSellBag:
                    moveToSellBag(i)
                else:
                    Items.Move(i, trashCan if trashCan else getSellBag(), 0)
                    Misc.Pause(dragTime)

#**********************************************************
# PROCESS CONTAINER & MAIN LOOP
#**********************************************************

def isContainerEmpty(container):
    c = Items.FindBySerial(container.Serial)
    if not c:
        return True
    return len(c.Contains) == 0

def findNewContainers():
    found = []
    for watch_chest_id in WATCH_CHESTS:
        chest = Items.FindBySerial(watch_chest_id)
        if not chest:
            Player.HeadMessage(33, f"Chest {hex(watch_chest_id)} not found!")
            continue

        if chest.OnGround and Player.DistanceTo(chest) > MAX_CHEST_RANGE:
            Player.HeadMessage(33, f"Chest {hex(watch_chest_id)} is too far!")
            continue

        Items.UseItem(chest)
        Misc.Pause(800)

        chest = Items.FindBySerial(watch_chest_id)
        if chest and chest.Contains:
            for item in chest.Contains:
                if item.ItemID in TARGET_CONTAINER_IDS and item.Serial not in processedContainers:
                    found.append(item)
        else:
            Player.HeadMessage(33, f"Chest {hex(watch_chest_id)} contents unavailable!")

    return found

def processContainer(container, isNested=False):
    if container.Serial in processedContainers:
        return

    Player.HeadMessage(65, f"Processing container: {hex(container.Serial)} (ID: {hex(container.ItemID)})")

    if isLocked(container):
        if Player.GetSkillValue('Lockpicking') <= MIN_LOCKPICKING_SKILL:
            Player.HeadMessage(33, f"Lockpicking <= {MIN_LOCKPICKING_SKILL}! Skipping locked container: " + hex(container.Serial))
            processedContainers.add(container.Serial)
            return

        Player.HeadMessage(33, "Locked container detected!")
        if lockpickchest(container):
            Misc.Pause(1000)
            if not disarmWithTelekinesis(container):
                return
            Items.UseItem(container.Serial)
            Misc.Pause(dragTime + 200)
        else:
            return
    else:
        Items.UseItem(container.Serial)
        Misc.Pause(dragTime + 200)

    # Check for and process any nested containers inside this container
    refreshed = Items.FindBySerial(container.Serial)
    if refreshed and refreshed.Contains:
        nested_containers = [
            item for item in list(refreshed.Contains)
            if item.ItemID in TARGET_CONTAINER_IDS and item.Serial not in processedContainers
        ]
        for sub in nested_containers:
            Player.HeadMessage(65, f"Found nested container: {hex(sub.Serial)} (ID: {hex(sub.ItemID)})")
            processContainer(sub, isNested=True)

    organizeItems(container.Serial)

    idStuffToolTips(container.Serial, 'weps')
    idStuffToolTips(container.Serial, 'armor')
    idStuffToolTips(container.Serial, 'bone')

    # Return the ID wand back to wandChest once the top-level container is finished
    if not isNested and Player.GetSkillValue('Item ID') < 80.0:
        returnIdWand()

    processedContainers.add(container.Serial)

    trashCan = getTrashCan()
    if isContainerEmpty(container) and trashCan:
        Player.HeadMessage(65, "Container empty, tossing to trash: " + hex(container.Serial))
        Items.Move(container.Serial, trashCan, 0)
        Misc.Pause(dragTime)
    else:
        Player.HeadMessage(65, "Finished container: " + hex(container.Serial))

# Main Watch Loop
chest_hexes = ", ".join([hex(c) for c in WATCH_CHESTS])
Player.HeadMessage(65, f"Chest watcher started for: {chest_hexes}")

while True:
    worldSave()
    containers = findNewContainers()

    if containers:
        Player.HeadMessage(65, f"Found {len(containers)} new containers")
        for c in containers:
            processContainer(c)
    else:
        Player.HeadMessage(55, "Scanning chests...")

    Misc.Pause(CHECK_INTERVAL)