last_hits = Player.Hits
P
while True:
    if Player.Hits < last_hits:
        Misc.SendMessage("Ouch detected")
        layer.ChatSay("ouch!")

    last_hits = Player.Hits
    Misc.Pause(100)
    
