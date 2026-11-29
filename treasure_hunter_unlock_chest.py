# ============================================================
# CHEST UNLOCK & TELEKINESIS TRAP DISARM
# Unlocks chest -> Moves 15 units -> Casts Telekinesis -> Returns
# ============================================================

import sys

LOCKPICK_ID = 0x14FC

# ============================
# HELPER FUNCTIONS
# ============================

def get_lockpicks():
    return Items.FindByID(LOCKPICK_ID, -1, Player.Backpack.Serial)

def attempt_lockpick_once(chest):
    Journal.Clear()

    lp = get_lockpicks()
    if not lp:
        Player.HeadMessage(33, "No lockpicks found!")
        return "no_lockpicks"

    Items.UseItem(lp)
    Target.WaitForTarget(10000, False)
    Target.TargetExecute(chest)
    Misc.Pause(1200)

    # Success conditions
    if Journal.Search("yields to your skill") or \
       Journal.Search("not locked") or \
       Journal.Search("This does not appear to be locked") or \
       Journal.Search("does not appear to be locked"):
        return "unlocked"

    # Fail condition
    if Journal.Search("fail"):
        return "failed"

    return "locked"

def is_chest_locked(chest):
    Journal.Clear()
    Items.UseItem(chest)
    Misc.Pause(600)

    for _ in range(15):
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

        Misc.Pause(500)

def open_with_telekinesis(chest):
    Player.HeadMessage(65, "Casting Telekinesis from safety...")
    Spells.CastMagery("Telekinesis")
    Target.WaitForTarget(3000, True)
    Target.TargetExecute(chest)
    Misc.Pause(800)

def move_to_location(x, y, z):
    """Pathfinds to location and waits until the player reaches it."""
    Player.PathFindTo(x, y, z)
    Misc.Pause(500)
    
    # Wait until movement finishes or stops changing distance
    timeout = 0
    while Misc.Distance(Player.Position.X, Player.Position.Y, x, y) > 1 and timeout < 25:
        Misc.Pause(300)
        timeout += 1

# ============================
# MAIN SCRIPT
# ============================

# Record initial player coordinates
start_x = Player.Position.X
start_y = Player.Position.Y
start_z = Player.Position.Z

Player.HeadMessage(65, "Select the treasure chest.")
chest_serial = Target.PromptTarget("Select treasure chest")
chest = Items.FindBySerial(chest_serial)

if not chest:
    Player.HeadMessage(33, "Chest not found.")
    sys.exit()

# 1. Unlock if needed
if is_chest_locked(chest):
    if not lockpick_chest(chest):
        Player.HeadMessage(33, "Lockpicking failed or aborted.")
        sys.exit()

# 2. Move 15 units away from starting position
Player.HeadMessage(65, "Moving 8 units away...")
safe_x = start_x + 8
safe_y = start_y + 8

move_to_location(safe_x, safe_y, start_z)

# 3. Cast Telekinesis on the chest from distance
open_with_telekinesis(chest_serial)

# 4. Return to start position
Player.HeadMessage(65, "Returning to starting position...")
move_to_location(start_x, start_y, start_z)

Player.HeadMessage(65, "Chest unlocked & disarmed!")