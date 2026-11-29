from System.Collections.Generic import List
from System import Int32
import sys
import winsound

# constants
delayTime = 800
beetle = 0x000B8CE4
gold = [0xeed]
# False if you don not have beetle 
beetleBag = True
heavy = Player.MaxWeight - 10

#check weight
def checkWeight():
    if Player.Weight >= heavy:
        Player.ChatSay(msgColor, 'Overweight, stopping!')
        sys.exit()
checkWeight()

#grab gold
tMapChest = Target.PromptTarget('Select container to process')
storageChest = Target.PromptTarget('Select where to dump')
self = Mobiles.FindBySerial(Player.Serial)

Organizer.RunOnce("gold", tMapChest, storageChest, delayTime) # gold to self

def goldToBeetle():
    sChest = Items.FindBySerial(storageChest)
    for s in sChest.Contains:
                if s.ItemID in gold:
                    if Player.Mount:
                        Mobiles.UseMobile(Player.Serial)
                        Misc.Pause(delayTime)
                        Items.Move(s, beetle, 0)
                        Misc.Pause(delayTime)
                    if not Player.Mount:
                        #Mobiles.UseMobile(beetle)
                        Misc.Pause(delayTime)
                        Items.Move(s, beetle, 0)
                        Misc.Pause(delayTime)
                        Mobiles.UseMobile(beetle)
goldToBeetle()

# Grab everything
# Gems
Organizer.RunOnce("gems", tMapChest, storageChest, delayTime)
# Armor
Organizer.RunOnce("armorwep", tMapChest, storageChest, delayTime)
# Regs
Organizer.RunOnce("regs", tMapChest, storageChest, delayTime)
# Junk
Organizer.RunOnce("junk", tMapChest, storageChest, delayTime)
# Everything else
Organizer.RunOnce("tmap dump", tMapChest, storageChest, delayTime)



# reset to tmap dump
Organizer.ChangeList("tmap dump") 




