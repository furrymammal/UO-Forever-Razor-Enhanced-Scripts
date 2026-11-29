from System import Byte
from System.Collections.Generic import List

# Function to check for red players on screen
def checkForRedPlayers():
    playerFilter = Mobiles.Filter()
    playerFilter.Enabled = True
    playerFilter.RangeMax = 18  # Set to your preferred max visual range
    playerFilter.IsHuman = True
    playerFilter.Notorieties = List[Byte]([Byte(6)])  # Only looking for red players (murderers)

    redPlayers = Mobiles.ApplyFilter(playerFilter)
    for redPlayer in redPlayers:
        # Check if the murderer is mounted
        if redPlayer.Mount:
            # Additional check for hue, if needed
            if redPlayer.Hue != 0:  # Assuming 0 is the normal hue for players
                Player.HeadMessage(30, "Hued mounted murderer found!")
            else:
                Player.HeadMessage(30, "Red mounted player found!")
            return True
    return False

# Function to execute recall or other actions
def recallOut():
    # Check if the character is invisible or a criminal
    Visible = Player.Visible
    Notoriety = Player.Notoriety
    if Visible == False or Notoriety in [4, 5, 6]:
        # If invisible or criminal, display a head message and do not recall
        Player.HeadMessage(30, "Cannot recall, I'm either invisible or a criminal.")
        return

    Player.ChatSay(690, "[recall TH") #UPDATE TO YOUR RECALL LOCATION HERE
    #Misc.Pause(1000)  # Pause for the recall spell to be cast

    # Direct followers after recall
    Player.ChatSay(690, "All follow me")
    Misc.Pause(250)
    Player.ChatSay(690, "All follow me")
    Misc.Pause(250)
    Player.ChatSay(690, "All follow me")
    Misc.Pause(250)
    Player.ChatSay(690, "All follow me")
    Misc.Pause(250)
    Player.ChatSay(690, "All follow me")
    Misc.Pause(250)
    Player.ChatSay(690, "All follow me")
    Misc.Pause(250)

# Main loop
Player.HeadMessage(30, "Anti-PK test script now running")    
while True:
    if checkForRedPlayers():
        recallOut()
        break
    Misc.Pause(100)  # Wait a bit before checking again