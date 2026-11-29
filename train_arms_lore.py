n = 0
while n < 9999:
    Player.UseSkill("Arms Lore")
    Target.WaitForTarget(500, False)
    Target.TargetExecute(0x4064AB25)
    Misc.Pause(1000)
    

