# ============================================================
#  RUN–HIDE–RETURN SAFETY SCRIPT (Misc.Pause version)
# ============================================================
from System import Byte
from System.Collections.Generic import List

# -----------------------------------------
# Save starting location
# -----------------------------------------
start_x = Player.Position.X
start_y = Player.Position.Y
start_z = Player.Position.Z

Misc.SendMessage("Starting location saved.", 68)


# -----------------------------------------
# Detect nearest hostile within 10 tiles
# -----------------------------------------
def get_nearby_hostile():
    flt = Mobiles.Filter()
    flt.Enabled = True
    flt.RangeMax = 10
    flt.Friend = False
    flt.Warmode = True
    flt.Notorieties = List[Byte]([Byte(3), Byte(4), Byte(5), Byte(6)])

    mobs = Mobiles.ApplyFilter(flt)
    if mobs:
        return mobs[0]
    return None


# -----------------------------------------
# Move away from monster using PathFind
# -----------------------------------------

def run_away(monster):
    dx = Player.Position.X - monster.Position.X
    dy = Player.Position.Y - monster.Position.Y

    if dx == 0 and dy == 0:
        dx = 1

    # Pick a simple direction
    if abs(dx) >= abs(dy):
        step_x = 1 if dx > 0 else -1
        step_y = 0
    else:
        step_x = 0
        step_y = 1 if dy > 0 else -1

    # Move only 3 hops of 3 tiles each (total ~9 tiles)
    for i in range(4):
        dest_x = Player.Position.X + (step_x * 3)
        dest_y = Player.Position.Y + (step_y * 3)

        Misc.SendMessage("Retreating to: " + str(dest_x) + ", " + str(dest_y), 55)
        Player.PathFindTo(dest_x, dest_y, Player.Position.Z)

        Misc.Pause(500)  # allow movement to start

    
# -----------------------------------------
# Hide safely (Misc.Pause version)
# -----------------------------------------
def hide_until_hidden():
    attempts = 0
    while Player.Visible:   # keep trying while you are still visible
        Player.UseSkill("Hiding")
        Misc.Pause(1000)
        attempts += 1
        if attempts > 10:
            break



# -----------------------------------------
# Return to starting location
# -----------------------------------------
def return_home():
    Misc.SendMessage("Returning to start...", 68)
    Player.PathFindTo(start_x, start_y, start_z)


# -----------------------------------------
# Main loop
# -----------------------------------------
Misc.SendMessage("Safety script active.", 68)

while True:
    monster = get_nearby_hostile()

    if monster:
        Misc.SendMessage("Hostile detected!", 33)

        # Run away
        run_away(monster)

        # Hide
        hide_until_hidden()

        # Wait 30 seconds (30,000 ms)
        Misc.SendMessage("Waiting 10 seconds...", 55)
        Misc.Pause(10000)

        # Return to original spot
        return_home()

        Misc.SendMessage("Back at starting point.", 68)

    Misc.Pause(200)
