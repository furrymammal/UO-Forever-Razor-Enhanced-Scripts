import time
import re
from System.Collections.Generic import List
from System import Byte

# System message on startup
Misc.SendMessage("Treasure Hunting Auto-Attack Script Initialized.", 68)

# -----------------------------------------
# Ability Configuration
# -----------------------------------------
CONCUSSIVE_CMD = "[UseActive 1 1"
SECONDARY_CMD = "[UseActive 1 2"

# Default fallback cooldowns (in seconds)
CONCUSSIVE_CD = 15.0
SECONDARY_CD = 10.0

# Delays (in seconds) to let the client/server settle
AFTER_CONCUSSIVE_DELAY = 0.8
TARGET_CURSOR_PAUSE_MS = 150

# Both abilities target the current hostile
SECONDARY_NEEDS_TARGET = True

# Track when each ability will next be available
next_concussive = 0.0
next_secondary = 0.0

# -----------------------------------------
# Helper: Check if a mobile is still alive/valid
# -----------------------------------------
def is_target_alive(target):
    live_mob = Mobiles.FindBySerial(target.Serial)
    if live_mob is None:
        return False
    # HitsMax == 0 means the client hasn't pulled HP yet, so treat as alive
    if live_mob.HitsMax > 0 and live_mob.Hits <= 0:
        return False
    return True

# -----------------------------------------
# Helper: Execute target or clear cursor on self if dead
# -----------------------------------------
def execute_target_or_self(target):
    if is_target_alive(target):
        Target.TargetExecute(target.Serial)
        return True
    else:
        Target.Self()
        Misc.SendMessage("Target died; cleared cursor on self.", 53)
        return False

# -----------------------------------------
# Helper: Safety check for any leftover stuck cursor
# -----------------------------------------
def clear_stuck_cursor():
    if Target.HasTarget():
        Target.Self()
        Misc.Pause(100)

# -----------------------------------------
# Detect cooldown from Journal messages
# -----------------------------------------
def check_journal_cooldown():
    lines = list(Journal.GetTextByType("Regular")) + list(Journal.GetTextByType("System"))
    for line in reversed(lines[-5:]):
        lower = line.lower()
        if any(word in lower for word in ["cooldown", "must wait", "wait", "seconds", "not ready"]):
            match = re.search(r"(\d+(?:\.\d+)?)\s*(?:sec|s)", lower)
            if match:
                return float(match.group(1))
    return None

# -----------------------------------------
# Use Class Abilities
# -----------------------------------------
def try_concussive_blast(target):
    global next_concussive
    now = time.time()

    if now < next_concussive:
        return False

    Journal.Clear()
    Target.SetLast(target)
    Player.ChatSay(0, CONCUSSIVE_CMD)

    # Wait up to 1.5s for the target cursor to appear
    if Target.WaitForTarget(1500, False):
        Misc.Pause(TARGET_CURSOR_PAUSE_MS)
        hit = execute_target_or_self(target)
        if hit:
            Player.HeadMessage(68, f"Concussive Blast -> {target.Name}!")
            next_concussive = now + CONCUSSIVE_CD
        else:
            next_concussive = now + 1.0
        time.sleep(AFTER_CONCUSSIVE_DELAY)
        return hit
    else:
        detected_cd = check_journal_cooldown()
        if detected_cd is not None:
            next_concussive = now + detected_cd
            Misc.SendMessage(f"Concussive Blast on cooldown: {detected_cd}s", 33)
        else:
            next_concussive = now + 1.5
        return False

def try_secondary_skill(target):
    global next_secondary
    now = time.time()

    if now < next_secondary:
        return False

    Journal.Clear()
    Target.SetLast(target)
    Misc.SendMessage(f"Casting secondary: {SECONDARY_CMD}", 68)
    Player.ChatSay(0, SECONDARY_CMD)

    if SECONDARY_NEEDS_TARGET:
        if Target.WaitForTarget(1500, False):
            Misc.Pause(TARGET_CURSOR_PAUSE_MS)
            hit = execute_target_or_self(target)
            if hit:
                Player.HeadMessage(68, f"Secondary Skill -> {target.Name}!")
                next_secondary = now + SECONDARY_CD
            else:
                next_secondary = now + 1.0
            return hit
        else:
            detected_cd = check_journal_cooldown()
            if detected_cd is not None:
                next_secondary = now + detected_cd
                Misc.SendMessage(f"Secondary skill on cooldown: {detected_cd}s", 33)
            else:
                next_secondary = now + 1.5
            return False
    else:
        time.sleep(0.3)
        detected_cd = check_journal_cooldown()
        if detected_cd is not None:
            next_secondary = now + detected_cd
            Misc.SendMessage(f"Secondary skill on cooldown: {detected_cd}s", 33)
            return False
        else:
            Player.HeadMessage(68, "Secondary Skill!")
            next_secondary = now + SECONDARY_CD
            return True

# -----------------------------------------
# Detect nearest hostile within 10 tiles
# -----------------------------------------
def get_nearby_hostile():
    flt = Mobiles.Filter()
    flt.Enabled = True
    flt.RangeMax = 10
    flt.Friend = False
    flt.Notorieties = List[Byte]([Byte(3), Byte(4), Byte(5), Byte(6)])  # Gray, Criminal, Enemy, Murderer

    mobs = Mobiles.ApplyFilter(flt)
    if mobs:
        return mobs[0]
    return None

# -----------------------------------------
# Main Auto-Attack Loop
# -----------------------------------------
def auto_attack():
    clear_stuck_cursor()

    target = get_nearby_hostile()
    
    if target:
        Target.SetLast(target)
        Player.Attack(target)
        Player.HeadMessage(33, f"Attacking: {target.Name}")

        # Attempt Concussive Blast
        used_concussive = try_concussive_blast(target)

        # Check target is still alive before firing secondary
        if used_concussive:
            if is_target_alive(target):
                Target.SetLast(target)
                try_secondary_skill(target)
            else:
                Misc.SendMessage("Target died after Concussive Blast; skipping secondary.", 53)
        else:
            try_secondary_skill(target)
        
        time.sleep(1.0)
    else:
        time.sleep(0.2)

# Run loop
while not Player.IsGhost:
    auto_attack()