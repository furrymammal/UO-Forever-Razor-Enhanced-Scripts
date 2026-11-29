# ItemID script by MatsaMilla v2 (Unified + Watcher Integrated)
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

sound = "D:\\Program Files\\CUO Launcher\\ClassicUO\\Data\\Plugins\\Razor-Enhanced\\Sounds\\pssst.wav"
dragTime = 800

#**********************************************************
# CHESTS
#**********************************************************

regChest = 0x44BC0C51
netChest = 0x44BC0C51
goldChest = 0x40CF793F
gemChest = 0x40CF793F
lvl8bag = 0x40AC4DB7
scrollChest = 0x40AC4DB7
goodChest = 0x410AD587

# Sell bag (Option A)
sellBag = 0x4488B624

# Scroll bags (1–8)
scrollBags = [
    0x40AC4DB7,0x40AC4DB7,0x40AC4DB7,0x40AC4DB7,
    0x40AC4DB7,0x40AC4DB7,0x40AC4DB7,0x40AC4DB7
]

#**********************************************************
# TRASH BARREL DETECTION
#**********************************************************

trashBarrelFilter = Items.Filter()
trashBarrelFilter.OnGround = 1
trashBarrelFilter.Movable = False
trashBarrelFilter.RangeMin = 0
trashBarrelFilter.RangeMax = 2
trashBarrelFilter.Graphics = List[Int32]([0x0E77])
trashBarrelFilter.Hues = List[Int32]([0x03B2])
trashcanhere = Items.ApplyFilter(trashBarrelFilter)

if not trashcanhere:
    Player.HeadMessage(1100, 'No trashcan nearby!')
    sys.exit()
else:
    trashCan = trashcanhere[0]

#**********************************************************
# CONSTANTS
#**********************************************************

msgColor = 45
stopWeight = 380
rightHand = Player.CheckLayer('RightHand')
leftHand = Player.CheckLayer('LeftHand')

loot = [0x2260,0x2831]
perk = [0x2dd5,0x1f18,0x2da3,0x166e,0x26BB,0x139B]
gold = [0xeed]
gems = [0xf16,0xf15,0xf19,0xf25,0xf21,0xf10,0xf26,0xf2d,0xf13,0x1F4C]
wands = [0xdf5,0xdf3,0xdf4,0xdf2]
regs = [0xf7a,0xf7b,0xf86,0xf84,0xf85,0xf88,0xf8d,0xf8c,0x0F7A]
net = [0x0DCA]

boneArmor = [0x1450,0x1f0b,0x1452,0x144f,0x1451,0x144e]

weps = [
0xf62,0x1403,0xe87,0x1405,0x1401,0xf52,0x13b0,0xdf0,0x1439,0x1407,0xe89,0x143d,0x13b4,0xe81,0x13f8,
0xf5c,0x143b,0x13b9,0xf61,0x1441,0x13b6,0xec4,0x13f6,0xf5e,0x13ff,0xec3,0xf43,0xf45,0xf4d,0xf4b,0x143e,
0x13fb,0x1443,0xf47,0xf49,0xe85,0xe86,0x13fd,0xf50,0x13b2,
]

armor = [
0x1b72,0x1b73,0x1b7b,0x1b74,0x1b79,0x1b7a,0x1b76,0x1408,0x1410,0x1411,0x1412,0x1413,0x1414,0x1415,
0x140a,0x140c,0x140e,0x13bb,0x13be,0x13bf,0x13ee,0x13eb,0x13ec,0x13f0,0x13da,0x13db,0x13d5,0x13d6,0x13dc,
0x13c6,0x13cd,0x13cc,0x13cb,0x13c7,0x1db9,0x1c04,0x1c0c,0x1c02,0x1c00,0x1c08,0x1c06,0x1c0a,
]

sellItems = [
0x1B72,0x13DB,0x13D5,0x13DA,0x1B7B,0x1DB9,0x13BB,0x1B79,0x13EB,0x1B7A,0x13F0,0x1C02,0x1C0C,
0x13EC,0x1B73,0x13DC,0x13BE,0x13EE,0x13D6,0x13BF
]

trash = [
0x171c,0x1717,0x1718,0x1544,0x1540,0x1713,0x1715,0x1714,0x1716,0x1717,0x1718,0x1719,0x171a,0x171b,
0x171c,0x2306,0x13f6,0xec4,0x1716,0x171c,0xe81,0xe86,0x0F43,0x1405
]

keepArmorMods = ['Invulnerability','Exceptional']
keepArmorHPMods = ['Indestructible','Fortified','Massive']
keepWepDmgMods = ['Power']
keepWepAccuracyMods = ['Supremely Accurate','Exceedingly Accurate']
keepProps = ['Vanquishing']
slayerProps = [
'Silver','Undead','Snake','Lizardman','Dragon','Reptile','Terathan',
'Orc Slaying','Ogre','Water','Earth','Elemental','Repond','Fey','Daemon',
'Exorcism','Poison','Arachnid'
]

lvl1Scrolls = [0x1f2e,0x1f2f,0x1f30,0x1f31,0x1f32,0x1f33,0x1f2d,0x1f34]
lvl2Scrolls = [0x1f35,0x1f36,0x1f37,0x1f38,0x1f39,0x1f3a,0x1f3b,0x1f3c]
lvl3Scrolls = [0x1f3d,0x1f3e,0x1f3f,0x1f40,0x1f41,0x1f42,0x1f43,0x1f44]
lvl4Scrolls = [0x1f45,0x1f46,0x1f47,0x1f48,0x1f49,0x1f4a,0x1f4b,0x1f4c]
lvl5Scrolls = [0x1f4d,0x1f4e,0x1f4f,0x1f50,0x1f51,0x1f52,0x1f53,0x1f54]
lvl6Scrolls = [0x1f55,0x1f56,0x1f57,0x1f58,0x1f59,0x1f5a,0x1f5b,0x1f5c]
lvl7Scrolls = [0x1f5d,0x1f5e,0x1f5f,0x1f60,0x1f61,0x1f62,0x1f63,0x1f64]
lvl8Scrolls = [0x1f65,0x1f66,0x1f67,0x1f68,0x1f69,0x1f6a,0x1f6b,0x1f6c]

#**********************************************************
# WORLD SAVE
#**********************************************************

def worldSave():
    if Journal.SearchByType('The world is saving, please wait.', 'Regular'):
        Misc.SendMessage('Pausing for world save', 33)
        while not Journal.SearchByType('World save complete.', 'Regular'):
            Misc.Pause(1000)
        Misc.SendMessage('Continuing', 33)
        Journal.Clear()

#**********************************************************
# ID + SORTING FUNCTIONS
#**********************************************************

def equipWand():
    global wandSerial
    player_bag = Items.FindBySerial(Player.Backpack.Serial)
    if leftHand:
        Player.UnEquipItemByLayer('LeftHand')
        Misc.Pause(dragTime)
    if not rightHand:
        for i in player_bag.Contains:
            if i.ItemID in wands:
                Player.EquipItem(i.Serial)
                Misc.Pause(dragTime)
                wandSerial = Player.GetItemOnLayer('RightHand').Serial
    elif Player.GetItemOnLayer('RightHand').ItemID in wands:
        wandSerial = Player.GetItemOnLayer('RightHand').Serial
    else:
        Player.ChatSay(33, "No Wands Found, Stopping Script")
        sys.exit()
    Misc.Pause(dragTime)

def idTarget():
    worldSave()
    if Player.GetRealSkillValue('Item ID') < 80:
        equipWand()
        Items.UseItem(wandSerial)
        Misc.Pause(100)
    else:
        Player.UseSkill('Item ID')
        Misc.Pause(100)
    if not Target.HasTarget():
        Misc.Pause(1000)
        idTarget()

def checkWeight():
    if Player.Weight >= stopWeight:
        Player.HeadMessage(msgColor, 'Go Sell this shit')
        winsound.PlaySound(sound, winsound.SND_ALIAS)
        sys.exit()

def idStuff(container, type):
    idContainer = Items.FindBySerial(container)

    if type == 'weps':
        idItems = weps
        tier1 = keepWepDmgMods
        tier2 = keepWepAccuracyMods
        worthlessBag = sellBag
    elif type == 'armor':
        idItems = armor
        tier1 = keepArmorMods
        tier2 = keepArmorHPMods
        worthlessBag = sellBag
    elif type == 'bone':
        idItems = boneArmor
        tier1 = keepArmorMods
        tier2 = ['Indestructible']
        worthlessBag = trashCan

    for i in idContainer.Contains:
        worldSave()
        if i.ItemID in idItems:
            checkWeight()
            Journal.Clear()
            idTarget()
            Target.WaitForTarget(1500)
            Target.TargetExecute(i.Serial)
            Misc.Pause(dragTime)
            Items.SingleClick(i)

            if any(Journal.Search(keep) for keep in keepProps):
                Items.Move(i, goodChest, 0)
                Misc.Pause(dragTime)

            elif any(Journal.Search(slash) for slash in tier1):
                if i.ItemID in sellItems:
                    Items.Move(i, worthlessBag, 0)
                    Misc.Pause(dragTime)
                elif any(Journal.Search(sub) for sub in tier2):
                    Items.Move(i, goodChest, 0)
                    Misc.Pause(dragTime)
                else:
                    Items.Move(i, worthlessBag, 0)
                    Misc.Pause(dragTime)

            else:
                Items.Move(i, worthlessBag, 0)
                Misc.Pause(dragTime)

def idStuffToolTips(container, type):
    idContainer = Items.FindBySerial(container)

    if type == 'weps':
        idItems = weps
        tier1 = keepWepDmgMods
        tier2 = keepWepAccuracyMods
        worthlessBag = sellBag
    elif type == 'armor':
        idItems = armor
        tier1 = keepArmorMods
        tier2 = keepArmorHPMods
        worthlessBag = sellBag
    elif type == 'bone':
        idItems = boneArmor
        tier1 = keepArmorMods
        tier2 = ['Indestructible']
        worthlessBag = trashCan

    for i in idContainer.Contains:
        worldSave()
        if i.ItemID in idItems:
            checkWeight()
            Journal.Clear()
            idTarget()
            Target.WaitForTarget(1500)
            Target.TargetExecute(i.Serial)
            Misc.Pause(dragTime)
            Items.WaitForProps(i,2000)
            props = Items.GetPropStringList(i)

            if any(elem in keepProps for elem in props):
                Items.Move(i, goodChest, 0)
                Misc.Pause(dragTime)

            elif any(elem in tier1 for elem in props):
                if i.ItemID in sellItems:
                    Items.Move(i, worthlessBag, 0)
                    Misc.Pause(dragTime)
                elif any(elem in tier2 for elem in props):
                    Items.Move(i, goodChest, 0)
                    Misc.Pause(dragTime)
                else:
                    Items.Move(i, worthlessBag, 0)
                    Misc.Pause(dragTime)

            else:
                Items.Move(i, worthlessBag, 0)
                Misc.Pause(dragTime)

def scrollSorter(item, destination):
    if sortScrolls:
        Items.Move(item, destination, 0)
        Misc.Pause(dragTime)
    else:
        if tossJunk:
            Items.Move(item, trashCan, 0)
            Misc.Pause(dragTime)

def organizeItems(container):
    idContainer = Items.FindBySerial(container)

    for i in idContainer.Contains:
        worldSave()
        if i.ItemID in loot:
            Items.Move(i, Player.Backpack.Serial, 0)
            Misc.Pause(dragTime)
        elif i.ItemID in perk:
            Items.Move(i, Player.Backpack.Serial, 0)
            Misc.Pause(dragTime)
        elif i.ItemID in gold:
            Items.Move(i, goldChest, 0)
            Misc.Pause(dragTime)
        elif i.ItemID in regs:
            Items.Move(i, regChest, 0)
            Misc.Pause(dragTime)
        elif i.ItemID in gems:
            Items.Move(i, gemChest, 0)
            Misc.Pause(dragTime)
        elif i.ItemID in net:
            Items.Move(i, netChest, 0)
            Misc.Pause(dragTime)
        elif i.ItemID in lvl8Scrolls:
            if keeplvl8Scrolls and not sortScrolls:
                Items.Move(i, scrollBags[7], 0)
                Misc.Pause(dragTime)

    for i in idContainer.Contains:
        if i.ItemID in lvl1Scrolls:
            scrollSorter(i, scrollBags[0])
        elif i.ItemID in lvl2Scrolls:
            scrollSorter(i, scrollBags[1])
        elif i.ItemID in lvl3Scrolls:
            scrollSorter(i, scrollBags[2])
        elif i.ItemID in lvl4Scrolls:
            scrollSorter(i, scrollBags[3])
        elif i.ItemID in lvl5Scrolls:
            scrollSorter(i, scrollBags[4])
        elif i.ItemID in lvl6Scrolls:
            scrollSorter(i, scrollBags[5])
        elif i.ItemID in lvl7Scrolls:
            scrollSorter(i, scrollBags[6])
        elif i.ItemID in lvl8Scrolls:
            scrollSorter(i, scrollBags[7])
        elif i.ItemID in trash:
            if tossJunk:
                Items.Move(i, trashCan, 0)
                Misc.Pause(dragTime)

#**********************************************************
# LOCKPICKING
#**********************************************************

def lockpickchest(chest):
    lockpicks = Items.FindByID(0x14FC, -1, Player.Backpack.Serial)
    if lockpicks == None:
        Player.HeadMessage(33, 'You have no lockpicks!')
        return

    Items.UseItem(lockpicks)
    lockedChest = Items.FindBySerial(chest.Serial)

    Player.HeadMessage(44, 'Unlocking chest...')
    Journal.Clear()

    while not (Journal.SearchByName('The lock quickly yields to your skill.', '') or
               Journal.SearchByType('This does not appear to be locked.', 'Regular')):

        Items.UseItem(lockpicks)
        Target.WaitForTarget(2000, True)
        Target.TargetExecute(lockedChest)
        Misc.Pause(4000)

        lockpicks = Items.FindByID(0x14FC, -1, Player.Backpack.Serial)
        if lockpicks == None:
            Player.HeadMessage(33, 'Ran out of lockpicks!')
            return

    return False

#**********************************************************
# WATCHER SYSTEM
#**********************************************************

WATCH_CHEST = 0x429BF3CB
CHECK_INTERVAL = 5000  # 5 seconds
TARGET_CONTAINER_IDS = [0x0E40, 0x0E76, 0x0E41, 0x0E7C, 0x09AB, 0x0E3C]  # metal chest + bag, normal crate for testing

# track containers we have already processed
processedContainers = set()

def isContainerEmpty(container):
    c = Items.FindBySerial(container.Serial)
    if not c:
        return True
    return len(c.Contains) == 0

def findNewContainers():
    chest = Items.FindBySerial(WATCH_CHEST)
    if not chest:
        Player.HeadMessage(33, "Watch chest not found!")
        return []

    found = []
    for item in chest.Contains:
        if item.ItemID in TARGET_CONTAINER_IDS and item.Serial not in processedContainers:
            found.append(item)
    return found

def processContainer(container):
    Player.HeadMessage(65, "Processing container: " + hex(container.Serial))

    # open container
    Items.UseItem(container)
    Misc.Pause(dragTime)

    # organize basic items
    organizeItems(container.Serial)

    # identify and sort weapons/armor/bone armor
    if toolTipsOn:
        idStuffToolTips(container.Serial, 'weps')
        idStuffToolTips(container.Serial, 'armor')
        idStuffToolTips(container.Serial, 'bone')
    else:
        idStuff(container.Serial, 'weps')
        idStuff(container.Serial, 'armor')
        idStuff(container.Serial, 'bone')

    # mark as processed
    processedContainers.add(container.Serial)

    # if empty, move container itself to trash
    if isContainerEmpty(container):
        Player.HeadMessage(65, "Container empty, moving to trash: " + hex(container.Serial))
        Items.Move(container, trashCan, 0)
        Misc.Pause(dragTime)
    else:
        Player.HeadMessage(65, "Container not empty, leaving in chest: " + hex(container.Serial))

    Player.HeadMessage(65, "Finished container: " + hex(container.Serial))

#**********************************************************
# MAIN WATCH LOOP
#**********************************************************

Player.HeadMessage(65, "Chest watcher started for chest: " + hex(WATCH_CHEST))

while True:
    worldSave()

    containers = findNewContainers()

    if containers:
        Player.HeadMessage(65, "Found " + str(len(containers)) + " new containers")
        for c in containers:
            processContainer(c)

    Misc.Pause(CHECK_INTERVAL)
