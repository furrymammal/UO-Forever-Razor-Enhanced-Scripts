# Chest watcher script that opens chests and processes them.
# Modified version of ItemID script by MatsaMilla v2 (Unified + Watcher Integrated)
# Refactored & Bugs Fixed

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
TARGET_CONTAINER_IDS = [0x0E40, 0x0E76, 0x0E41, 0x0E7C, 0x09AB, 0x0E3C, 0x0E3D, 0x0E75]

#**********************************************************
# CONSTANTS & LISTS
#**********************************************************

msgColor = 45
stopWeight = 380

loot = [0x2260, 0x2831]
perk = [0x2DD5, 0x1F18, 0x2DA3, 0x166E, 0x26BB, 0x139B]
gold = [0x0EED]
gems = [0x0F16, 0x0F15, 0x0F19, 0x0F25, 0x0F21, 0x0F10, 0x0F26, 0x0F2D, 0x0F13, 0x1F4C]
wands = [0x0DF5, 0x0DF3, 0x0DF4, 0x0DF2]
regs = [0x0F7A, 0x0F7B, 0x0F86, 0x0F84, 0x0F85, 0x0F88, 0x0F8D, 0x0F8C]
net = [0x0DCA]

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
    Player.UseSkill('Item ID')
    Misc.Pause(100)
    if not Target.HasTarget():
        Misc.Pause(1000)

#**********************************************************
# LOCK & TRAP HANDLERS
#**********************************************************

def isLocked(container):
    Journal.Clear()
    Items.UseItem(container)
    Misc.Pause(dragTime)
    if Journal.Search("locked") or Journal.Search("appears to be locked"):
        return True
    return False

def lockpickchest(chest):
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
        Target.TargetExecute(chest)
        Misc.Pause(2500)

        if Journal.SearchByName('The lock quickly yields to your skill.', '') or \
           Journal.SearchByType('This does not appear to be locked.', 'Regular'):
            return True

        lockpicks = Items.FindByID(0x14FC, -1, Player.Backpack.Serial)
        if not lockpicks:
            Player.HeadMessage(33, 'Ran out of lockpicks!')
            return False

def useRemoveTrap(container):
    Player.HeadMessage(65, "Using Remove Trap on container...")
    Journal.Clear()
    Player.UseSkill("Remove Trap")
    Target.WaitForTarget(5000, False)
    Target.TargetExecute(container.Serial)
    Misc.Pause(3000)

    if Journal.Search("You successfully disarm"):
        Player.HeadMessage(65, "Trap removed successfully!")
    elif Journal.Search("doesn't appear to be trapped"):
        Player.HeadMessage(65, "Container is not trapped.")
    else:
        Player.HeadMessage(33, "Remove Trap finished.")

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

        if item_id in loot or item_id in perk:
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

        # Ground range check using Razor Enhanced property .OnGround
        if chest.OnGround and Player.DistanceTo(chest) > MAX_CHEST_RANGE:
            Player.HeadMessage(33, f"Chest {hex(watch_chest_id)} is too far!")
            continue

        # Force open watch chest to fetch container contents from server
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

def processContainer(container):
    Player.HeadMessage(65, "Processing container: " + hex(container.Serial))

    if isLocked(container):
        Player.HeadMessage(33, "Locked container detected!")
        if lockpickchest(container):
            Misc.Pause(1500)
            useRemoveTrap(container)
            Misc.Pause(1500)
            Items.UseItem(container)
            Misc.Pause(dragTime)
    else:
        Items.UseItem(container)
        Misc.Pause(dragTime)

    organizeItems(container.Serial)

    idStuffToolTips(container.Serial, 'weps')
    idStuffToolTips(container.Serial, 'armor')
    idStuffToolTips(container.Serial, 'bone')

    processedContainers.add(container.Serial)

    trashCan = getTrashCan()
    if isContainerEmpty(container) and trashCan:
        Player.HeadMessage(65, "Container empty, tossing to trash: " + hex(container.Serial))
        Items.Move(container, trashCan, 0)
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