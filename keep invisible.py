# ==============================================================================
# Auto Invisibility (State-Based, 120s Max) - UO Forever (IronPython 2.7)
# ==============================================================================
import time

# --- CONFIGURATION ---
MAX_RUNTIME_SEC = 240.0       # Stop recasting after 120 seconds
CAST_TIMEOUT_MS = 2500        # Max wait for target cursor (6th circle spell)
MIN_MANA_REQUIRED = 20        # Invisibility base mana cost is 20
PAUSE_WHILE_POISONED = True   # Avoid wasting mana/fizzling if poisoned
LOOP_DELAY_MS = 200           # Main loop tick rate


def is_invisible():
    """Checks both the buff bar and character visibility state."""
    return Player.BuffsExist("Invisibility") or (not Player.Visible)


def is_busy_casting():
    """Checks if a spell is currently being cast or waiting on a target cursor."""
    if hasattr(Spells, "IsCasting") and Spells.IsCasting():
        return True
    if Target.HasTarget():
        return True
    return False


def wait_for_active_cast():
    """Pauses the script while another spell is casting or holding a cursor."""
    while is_busy_casting():
        Misc.Pause(100)


def cast_invis_self():
    """Casts Invisibility on self once any active spell finishes."""
    wait_for_active_cast()

    if Player.Mana < MIN_MANA_REQUIRED:
        Player.HeadMessage(33, "[Auto-Invis] Low Mana!")
        Misc.Pause(2000)
        return False

    Journal.Clear()
    Spells.CastMagery("Invisibility")

    if Target.WaitForTarget(CAST_TIMEOUT_MS, False):
        Target.Self()
        # Brief pause so the server registers the buff before the next loop check
        Misc.Pause(400)

        if is_invisible():
            Player.HeadMessage(68, "[Invis] Active")
            return True
    else:
        if Journal.Search("fizzles") or Journal.Search("concentration"):
            Player.HeadMessage(33, "[Auto-Invis] Fizzled - retrying...")
        Misc.Pause(500)

    return False


def main():
    start_time = time.time()
    Player.HeadMessage(68, "Auto-Invisibility Started (120s limit)")

    while not Player.IsGhost:
        # 1. Stop the script once 120 seconds have passed
        #if (time.time() - start_time) >= MAX_RUNTIME_SEC:
            #Player.HeadMessage(55, "Auto-Invisibility Stopped (120s elapsed)")
            #return

        # 2. Yield if you are mid-cast or holding an active target cursor
        wait_for_active_cast()

        # 3. Optional poison safety check
        if PAUSE_WHILE_POISONED and Player.Poisoned:
            Misc.Pause(1000)
            continue

        # 4. Cast if not currently invisible or hidden
        if not is_invisible():
            cast_invis_self()

        Misc.Pause(LOOP_DELAY_MS)

    Player.HeadMessage(33, "Auto-Invisibility Stopped (Dead)")


if __name__ == "__main__":
    main()