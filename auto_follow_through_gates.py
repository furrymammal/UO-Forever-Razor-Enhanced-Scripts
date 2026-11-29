import time
import clr
clr.AddReference('System')
from System import Int32
from System.Collections.Generic import List

# --- CONFIGURATION ---
FOLLOW_DISTANCE = 1         # Tiles to stay behind the target
MAX_VALID_STEP = 12         # Ignore coordinate updates further than this (prevents chasing destination coords)
GATE_SEARCH_RADIUS = 3      # Tiles around the target's pre-gate tile to look for a gate
LOOP_DELAY_MS = 150         # Fast loop so we catch the exact pre-gate tile
GUMP_BUTTON_ID = 1          # Button ID to click on the gate gump (usually 1 on UO Forever)

# Standard + UO Forever custom Moongate Item IDs
MOONGATE_IDS = [
    0x0F6C,  # Blue Moongate
    0x0DDA,  # Red Moongate
    0x1FD4,  # Black Moongate
    0x1FE7,  # White Moongate
    0x0F6D, 0x0F6E, 0x0F6F, 0x0F70,
    0x4B8F, 0x4BCB, 0x373A
]


def get_direction(from_x, from_y, to_x, to_y):
    dx = to_x - from_x
    dy = to_y - from_y

    if dx == 0 and dy < 0:
        return "North"
    elif dx > 0 and dy < 0:
        return "Northeast"
    elif dx > 0 and dy == 0:
        return "East"
    elif dx > 0 and dy > 0:
        return "Southeast"
    elif dx == 0 and dy > 0:
        return "South"
    elif dx < 0 and dy > 0:
        return "Southwest"
    elif dx < 0 and dy == 0:
        return "West"
    elif dx < 0 and dy < 0:
        return "Northwest"
    return None


def walk_to_tile(dest_x, dest_y, timeout=4.0):
    """Walks the player directly onto (dest_x, dest_y). Returns True if arrived or teleported."""
    start_x = Player.Position.X
    start_y = Player.Position.Y
    start_map = Player.Map
    start_time = time.time()

    while Player.Position.X != dest_x or Player.Position.Y != dest_y:
        # Stop if a gump already popped up or we already teleported
        if Gumps.HasGump():
            return True
        if Player.Map != start_map or max(abs(Player.Position.X - start_x), abs(Player.Position.Y - start_y)) > 20:
            return True

        if time.time() - start_time > timeout:
            return False

        direction = get_direction(Player.Position.X, Player.Position.Y, dest_x, dest_y)
        if direction:
            Player.Run(direction)
            Misc.Pause(140)

    return True


def find_gate_at(x, y):
    """Finds any moongate item near (x, y), falling back to any non-static ground item on that exact tile."""
    # 1. Check known Moongate IDs near the target's last position
    gate_filter = Items.Filter()
    gate_filter.Enabled = True
    gate_filter.RangeMax = 18
    gate_filter.Graphics = List[Int32](MOONGATE_IDS)

    gates = Items.ApplyFilter(gate_filter)
    if gates:
        nearby = [
            g for g in gates
            if max(abs(g.Position.X - x), abs(g.Position.Y - y)) <= GATE_SEARCH_RADIUS
        ]
        if nearby:
            return min(nearby, key=lambda g: max(abs(g.Position.X - x), abs(g.Position.Y - y)))

    # 2. Fallback: Check for ANY item sitting on the exact tile where the player vanished
    all_filter = Items.Filter()
    all_filter.Enabled = True
    all_filter.RangeMax = 18
    all_filter.OnGround = True

    all_items = Items.ApplyFilter(all_filter)
    if all_items:
        exact_tile_items = [
            item for item in all_items
            if item.Position.X == x and item.Position.Y == y
        ]
        if exact_tile_items:
            return exact_tile_items[0]

    return None


def main():
    Misc.SendMessage("Select the player you want to follow...", 68)
    target_serial = Target.PromptTarget()

    if target_serial <= 0:
        Misc.SendMessage("No valid target selected.", 33)
        return

    target_mob = Mobiles.FindBySerial(target_serial)
    if not target_mob:
        Misc.SendMessage("Could not locate target mobile.", 33)
        return

    Misc.SendMessage("Following: {}".format(target_mob.Name), 68)

    last_x = target_mob.Position.X
    last_y = target_mob.Position.Y

    while Player.Connected:
        target_mob = Mobiles.FindBySerial(target_serial)

        if target_mob:
            curr_x = target_mob.Position.X
            curr_y = target_mob.Position.Y

            # Ignore destination coordinate spikes when target enters a gate
            step_jump = max(abs(curr_x - last_x), abs(curr_y - last_y))
            if step_jump <= MAX_VALID_STEP:
                last_x = curr_x
                last_y = curr_y

                dist = max(abs(Player.Position.X - last_x), abs(Player.Position.Y - last_y))
                if dist > FOLLOW_DISTANCE:
                    direction = get_direction(Player.Position.X, Player.Position.Y, last_x, last_y)
                    if direction:
                        Player.Run(direction)
            else:
                # Target just jumped across the map—treat as vanished and trigger gate sequence immediately
                target_mob = None

        if not target_mob:
            Misc.SendMessage("Target gated! Moving to last tile ({}, {})...".format(last_x, last_y), 53)

            # Check if there is a gate item near their last tile so we step on the exact gate tile
            gate = find_gate_at(last_x, last_y)
            gate_x = gate.Position.X if gate else last_x
            gate_y = gate.Position.Y if gate else last_y

            # Walk directly onto the gate / last known tile
            walk_to_tile(gate_x, gate_y)
            Misc.Pause(350)

            # If no gump opened on step-in, double-click the gate
            if not Gumps.HasGump() and gate:
                Items.UseItem(gate)
                Misc.Pause(450)

            # Click the confirmation gump to travel through
            if Gumps.HasGump():
                gump_id = Gumps.CurrentGump()
                Gumps.SendAction(gump_id, GUMP_BUTTON_ID)
                Misc.SendMessage("Clicked gate gump (ID: 0x{:X}).".format(gump_id), 68)
                Misc.Pause(800)
            else:
                # Wait briefly in case we already teleported without a gump
                Misc.Pause(600)

            # Re-acquire target on the other side
            target_mob = Mobiles.FindBySerial(target_serial)
            if target_mob:
                Misc.SendMessage("Re-acquired {}!".format(target_mob.Name), 68)
                last_x = target_mob.Position.X
                last_y = target_mob.Position.Y

        Misc.Pause(LOOP_DELAY_MS)


if __name__ == "__main__":
    main()