# ============================================================
# Remove Trap Loop – Smart Version (Auto-Trap if Not Trapped)
# ============================================================

CHEST_SERIAL = 1113618186   # replace with your chest serial
CHEST_ITEMID = 0x1EBC       # chest graphic
GUMP_ID = 0x38920ABD        # remove trap gump

DRAG_DELAY = 600
REMOVE_TRAP_DELAY = 8000

def worldSave():
    if Journal.SearchByType('The world is saving, please wait.', 'Regular'):
        Misc.SendMessage('World save detected, pausing...', 33)
        while not Journal.SearchByType('World save complete.', 'Regular'):
            Misc.Pause(1000)
        Misc.SendMessage('Continuing...', 33)
        Journal.Clear()

def openChest():
    Items.UseItemByID(CHEST_ITEMID, 0x0000)
    Misc.Pause(DRAG_DELAY)

def sendRemoveTrapGump():
    if Gumps.WaitForGump(GUMP_ID, 1000):
        Gumps.SendAction(GUMP_ID, 2)
        Misc.Pause(200)

def targetChest():
    Target.WaitForTarget(1000, False)
    Target.TargetExecute(CHEST_SERIAL)
    Misc.Pause(300)

def trapChest():
    # --------------------------------------------------------
    # PLACEHOLDER: Replace with your preferred trap method
    # --------------------------------------------------------
    Misc.SendMessage("Chest is not trapped — trapping it now!", 65)
    openChest()
    
    Misc.Pause(500)
    Gumps.WaitForGump(0x38920abd, 1000)
    Gumps.SendAction(0x38920abd, 2)
    Target.WaitForTarget(1000, False)
    Target.TargetExecute(CHEST_SERIAL)
    Misc.Pause(1000)

   

def useRemoveTrap():
    Journal.Clear()

    Player.UseSkill("Remove Trap")
    Misc.Pause(500)
    Target.WaitForTarget(10000, False)
    Target.TargetExecute(CHEST_SERIAL)
    Misc.Pause(REMOVE_TRAP_DELAY)

    # --------------------------------------------------------
    # CHECK FOR "NOT TRAPPED" MESSAGE
    # --------------------------------------------------------
    if Journal.Search("doesn't appear to be trapped"):
        trapChest()
        Journal.Clear()

# ============================================================
# MAIN LOOP
# ============================================================

Misc.SendMessage("Smart Remove Trap Loop Started", 65)

while True:
    worldSave()

    openChest()
    sendRemoveTrapGump()
    targetChest()

    useRemoveTrap()
