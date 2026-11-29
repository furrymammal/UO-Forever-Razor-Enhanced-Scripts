#** This script utilizes organizers in Razor Enhanced
from System.Collections.Generic import List
from System import Int32
import sys
import winsound

# constant chests
sortChest = 0x429BF3CB
supplyChest = 0x40F67E9C
#regChest = 0x44BC0C51
goldChest = 0x40F6728F
gemChest = 0x40F67F0D
trashCan = 0x40BB0087
wepChest = 0x40F69646
armorChest = 0x40F6969A
#wandChest = 0x4252115D
delayTime = 400

containerToOrganize = Target.PromptTarget('Select container to process')
# Junk
Organizer.RunOnce("junk", containerToOrganize, trashCan, delayTime)
# Weps
Organizer.RunOnce("weps", containerToOrganize, wepChest, delayTime)
# Armor
Organizer.RunOnce("armor", containerToOrganize, armorChest, delayTime)
# Gems
Organizer.RunOnce("gems", containerToOrganize, gemChest, delayTime)
# Supplies
Organizer.RunOnce("supplies", containerToOrganize, supplyChest, delayTime)

# Everything else to sort box
Organizer.RunOnce("tmap dump", containerToOrganize, sortChest, delayTime)



# reset to bank
Organizer.ChangeList("bank") 

