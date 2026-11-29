cMacroName = "Smoke Bomb"
loopInterval = 16000  # Total time between casts (in ms)
clickDelay = 50  # Delay before targeting location

while True:
    CUO.PlayMacro(cMacroName)
    Player.HeadMessage(66, "Smoke Bomb used")

    # Wait briefly before targeting your location
    Misc.Pause(clickDelay)

    # Get current map position and target it
    pos = Player.Position
    Target.TargetExecute(pos.X, pos.Y, pos.Z)

    # Wait out the rest of the cooldown
    Misc.Pause(loopInterval - clickDelay)