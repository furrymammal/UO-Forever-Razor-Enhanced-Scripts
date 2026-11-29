# Original Script by J.Lebowski
# Updated by MeesaJarJar
# Updated to use CLR Cursor to activate relics manually in replacement of CUO methods
from System import DateTime
import Misc
import clr
clr.AddReference("System.Windows.Forms")
from System.Windows.Forms import Cursor

smoke_bomb_cooldown = 15  
last_smoke_bomb_time = None

def use_smoke_bomb():
    global last_smoke_bomb_time
    Player.Walk("South")
    Player.Walk("South")
    Player.Walk("North")
    Player.Walk("North")
    Player.HeadMessage(33, "Attempting to use Smoke Bomb...")  
    clickLocation(clickX,clickY)
    last_smoke_bomb_time = DateTime.Now  
    Misc.Pause(500)  
    Player.HeadMessage(33, "Smoke Bomb used.") 

def clickLocation(x,y):
    Misc.FocusUOWindow()
    Misc.LeftMouseClick(x, y, False)
    Misc.LeftMouseClick(x, y, False)
    
def loop_smoke_bomb():
    global last_smoke_bomb_time

    while True:
        current_time = DateTime.Now  

        if last_smoke_bomb_time is None or (current_time - last_smoke_bomb_time).TotalSeconds >= smoke_bomb_cooldown:
            use_smoke_bomb()  
            Misc.Pause(400)
            Target.Self()
        else:
            time_left = smoke_bomb_cooldown - (current_time - last_smoke_bomb_time).TotalSeconds
            Player.HeadMessage(1111,int(time_left))    

        Misc.Pause(1000)

        Target.AttackTargetFromList("greymobs")
        Target.SetLastTargetFromList("greymobs")
        
def startup():
    global clickX, clickY
    
    Player.HeadMessage(64,"MOVE YOUR MOUSE TO THE LOCATION YOU WANNA CLICK! ")
    Misc.Pause(1000)
    Player.HeadMessage(168,"You have Two Seconds.")
    Misc.Pause(2000)
    screen_position = Cursor.Position
    clickX, clickY = screen_position.X, screen_position.Y
    Misc.FocusUOWindow()
    Player.HeadMessage(0,"Click Location Taken!" + str(clickX) + " , " + str(clickY))
    
startup()
loop_smoke_bomb()