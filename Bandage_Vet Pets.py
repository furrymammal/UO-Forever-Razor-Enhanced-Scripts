# This script relys on Bandage_Timer.py, if you do not have it, it will not work
# Add the serials of pets you want to heal to the petList
from System.Collections.Generic import List
from System import Byte
import sys

#Pet list you can add to it by putting the Serial of the pet in the list. 
petList = [
 0x002B996D,# Falcor
 0x0007DC3D,# Steve
 0x000E7D0D, #Artax
 0x002433DA, #Sebastian
 0x001278C7, #birdie
 0x0003604C, #a dung beetle
 0x0002191A, #squirt
 0x0016A03D, #buffpony77
 0x0010AC32, #crab
 0x00144250, #scorpion a
 0x0010D172, #scorpion b
 0x001847E6, #scorpion c
 0x0004BE8C  #Stetson
]

# quits if you have less than 80 HP
if Player.GetRealSkillValue('Veterinary') < 80:
    Misc.SendMessage('Not enough vet skill, stopping',33)
    sys.exit()
    
healing = None
while True:
    init = 0
    plist = []
    for i in petList:
        healPet = Mobiles.FindBySerial(i)
        if healPet:
            if healPet.Hits != int(0) and Player.InRangeMobile(healPet, int(1.5)):
                plist.append(healPet.Serial)
    for j in plist:
        if init == 0:
            healing = Mobiles.FindBySerial(j)
            init = 1
        healPet = Mobiles.FindBySerial(j)
        if healPet:
            if healPet.Hits <= healing.Hits or healPet.Poisoned:
                healing = Mobiles.FindBySerial(healPet.Serial)
    if healing:
        pet2Heal = Mobiles.FindBySerial(healing.Serial)
        if pet2Heal:
            if (pet2Heal.Hits < int(23) or pet2Heal.Poisoned) and Player.InRangeMobile(pet2Heal, int(1.5)):
                if Misc.ReadSharedValue('bandageDone') == True and Player.Visible:
                    prevTarget = Target.Last()
                    if Target.HasTarget( ) == False:
                        Misc.SendMessage("Healing " + pet2Heal.Name, 33)  
                        Items.UseItemByID(0x0E21, -1)
                        Target.WaitForTarget(1500)
                        Target.TargetExecute(pet2Heal)
                        Misc.Pause(600)
    
    Misc.Pause(10)