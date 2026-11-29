from System.Collections.Generic import List
from System import Int32
import sys

dragTime = 800

# constant chests
containerToOrganize = 0x410AD587
vanqChest = 0x403D7A5F
powerChest = 0x403D7A64
sellBag = 0x4488B624
slayerChest = 0x403D7A59
lesserSlayerChest = 0x403D7A5B
stopWeight = 380

weps = [0xf62,0x1403,0xe87,0x1405,0x1401,0xf52,0x13b0,0xdf0,0x1439,0x1407,0xe89,0x143d,0x13b4,0xe81,0x13f8,
0xf5c,0x143b,0x13b9,0xf61,0x1441,0x13b6,0xec4,0x13f6,0xf5e,0x13ff,0xec3,0xf43,0xf45,0xf4d,0xf4b,0x143e,
0x13fb,0x1443,0xf47,0xf49,0xe85,0xe86,0x13fd,0xf50,0x13b2,]

keepWepDmgMods = ['Power'] # 'Force', 'Might', 'Ruin'
keepWepAccuracyMods = ['Supremely Accurate','Exceedingly Accurate'] # 'Eminently Accurate', 'Surpassingly Accurate', 'Accurate'
keepProps = ['Vanquishing']
greaterSlayerProps = ['Silver','Reptile','Terathan','Elemental','Repond','Fey','Exorcism']
lesserSlayerProps = ['Undead','Snake','Lizardman','Dragon','Terathan',
'Orc Slaying','Ogre','Water','Earth','Exorcism','Poison','Arachnid', 'Scorpion','Flame','Vacuum','Gargoyle','Spider']

slayerProps = ['Silver','Undead','Snake','Lizardman','Dragon','Reptile','Terathan',
'Orc Slaying','Ogre','Water','Earth','Elemental','Repond','Fey','Daemon','Exorcism','Poison','Arachnid']
# 'Scorpion','Flame','Vacuum','Gargoyle','Spider'

# useless items no matter how good they are, aka bad shields & ringmail
sellItems = [ 0x1B72,0x13DB,0x13D5,0x13DA,0x1B7B,0x1DB9,0x13BB,0x1B79,0x13EB,0x1B7A,0x13F0,0x1C02,0x1C0C,
0x13EC,0x1B73,0x13DC,0x13BE,0x13EE,0x13D6,0x13BF ]

def worldSave():
    if Journal.SearchByType('The world is saving, please wait.', 'Regular' ):
        Misc.SendMessage('Pausing for world save', 33)
        while not Journal.SearchByType('World save complete.', 'Regular'):
            Misc.Pause(1000)
        Misc.SendMessage('Continuing', 33)
        Journal.Clear()
def checkWeight():
    if Player.Weight >= stopWeight:
        Player.HeadMessage(msgColor, 'Go Sell this shit')
        winsound.PlaySound(sound, winsound.SND_ALIAS)
        sys.exit()
        
def idTarget():
    worldSave()
    Player.UseSkill('Item ID')
    Misc.Pause(100)
    if not Target.HasTarget():
        Misc.Pause(1000)
        idTarget()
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
            #Move by category
            if any(Journal.Search(keep) for keep in keepProps):
                #** Good Stuff Move **
                Items.Move(i, vanqChest, 0) #Vanqs
                Misc.Pause(dragTime)
            elif any(Journal.Search(keep) for keep in keepWepDmgMods):
                Items.Move(i, powerChest, 0) #Power
                Misc.Pause(dragTime)
            elif any(Journal.Search(keep) for keep in greaterSlayerProps):
                Items.Move(i, slayerChest, 0) #Super Slayers
                Misc.Pause(dragTime)   
            elif any(Journal.Search(keep) for keep in lesserSlayerProps):
                Items.Move(i, lesserSlayerChest, 0) #Lesser Slayers
                Misc.Pause(dragTime)   
            elif any(Journal.Search(slash) for slash in tier1):
                #moves items if in sell ids
                if i.ItemID in sellItems:
                    #** Sell Stuff Move **
                    Items.Move(i, worthlessBag, 0)
                    Misc.Pause(dragTime)
                elif any(Journal.Search(sub) for sub in tier2):
                    #** Good Stuff Move **
                    Items.Move(i, worthlessBag, 0) #Power
                    Misc.Pause(dragTime)
                else:
                    #** Sell Stuff Move **
                    Items.Move(i, worthlessBag, 0)
                    Misc.Pause(dragTime)
            else:
                #** Sell Stuff Move **
                Items.Move(i, worthlessBag, 0)
                Misc.Pause(dragTime)       
                
                
 #Lets do stuff
idStuff(containerToOrganize, 'weps') 