import time
from System.Collections.Generic import List
from System import Byte

# System message on startup
Misc.SendMessage("Treasure Hunting Auto-Attack Script Initialized.", 68)

# -----------------------------------------
# Detect nearest hostile within 10 tiles
# -----------------------------------------
def get_nearby_hostile():
    flt = Mobiles.Filter()
    flt.Enabled = True
    flt.RangeMax = 10
    flt.Friend = False
    flt.Notorieties = List[Byte]([Byte(3), Byte(4), Byte(5), Byte(6)])  # Gray, Criminal, Enemy, Murderer

    mobs = Mobiles.ApplyFilter(flt)
    if mobs:
        return mobs[0]
    return None

# -----------------------------------------
# Main Auto-Attack Loop
# -----------------------------------------
def auto_attack():
    target = get_nearby_hostile()
    
    if target:
        # Directly target and attack
        Target.SetLast(target)
        Player.Attack(target)
        
        # System status feedback
        Player.HeadMessage(33, f"Attacking: {target.Name}")
        
        # Brief pause to prevent action flooding
        time.sleep(1.0)
    else:
        # Scan delay when no hostiles are present
        time.sleep(0.2)

# Run loop
while not Player.IsGhost:
    auto_attack()