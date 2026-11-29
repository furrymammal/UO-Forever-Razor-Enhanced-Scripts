while True:
    Misc.Pause(1000)
    if Player.Gold > 1000:
        
        sPlayer = 0x0001929B
        sBeetle = 0x000B8CE4
        sBeetlePack = 1094876701


        Mobiles.UseMobile(sPlayer)
        Misc.Pause(600)
        Organizer.RunOnce("move_to_beetle",Player.Backpack.Serial,sBeetlePack,300)
        Misc.Pause(600)
        Mobiles.UseMobile(sBeetle) 