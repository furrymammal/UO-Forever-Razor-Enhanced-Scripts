# ============================
# BACKPACK REBUILD + BAG DROP TEST
# ============================

from System import Byte
import sys

BAG_ID = 0x0E76

def rebuild_backpack():
    # Close backpack
    Player.UseSkill("Hiding")  # any action that forces UI refresh
    Misc.Pause(500)

    # Explicitly close gump
    Gumps.CloseGump(0)
    Misc.Pause(300)

    # Reopen backpack
    Items.UseItem(Player.Backpack.Serial)
    Misc.Pause(800)

    # Force Razor to wait for contents
    Items.WaitForContents(Player.Backpack.Serial, 3000)
    Misc.Pause(800)

def find_one_bag():
    bags = [item for item in Player.Backpack.Contains if item.ItemID == BAG_ID]
    if len(bags) == 0:
        Player.HeadMessage(33, "No bags found in TOP LEVEL of backpack.")
        sys.exit()
    return bags[0]

# ============================
# MAIN
# ============================

Player.HeadMessage(65, "Rebuilding backpack...")

rebuild_backpack()

bag = find_one_bag()

Player.HeadMessage(65, "Bag serial after rebuild: {}".format(hex(bag.Serial)))

Misc.Pause(800)

Player.HeadMessage(65, "Attempting drop...")
Misc.Pause(500)
Items.DropItemGroundSelf(bag.Serial, 1)

Misc.Pause(1500)

# Check ground
f = Items.Filter()
f.OnGround = True
f.RangeMax = 2
ground = Items.ApplyFilter(f)

bags = [i for i in ground if i.ItemID == BAG_ID]

if len(bags) >= 1:
    Player.HeadMessage(65, "SUCCESS: Bag dropped.")
else:
    Player.HeadMessage(33, "FAILURE: Bag did NOT drop.")
