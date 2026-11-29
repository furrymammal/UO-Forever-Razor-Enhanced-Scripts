# Razor Enhanced - Cartography Trainer (City Maps -> World Maps to 100.0)
# IronPython 2.7

TARGET_SKILL = 100.0
WORLD_MAP_SKILL_THRESHOLD = 65.0

# Item IDs
MAPMAKERS_PEN_ID = 0x0FBF
CRAFTED_MAP_ID = 0x14EC
TRASH_BARREL_IDS = [0x0E77, 0x0E78]

# Gump Settings
CRAFT_GUMP_ID = 0x38920ABD
MAPS_CATEGORY_BUTTON_ID = 1   # Left-side "Maps" category button
CITY_MAP_BUTTON_ID = 9        # City Map button (used below 65.0)
WORLD_MAP_BUTTON_ID = 23      # World Map button (used at 65.0+; try 16 if Sea Chart isn't listed)

# Timing (in milliseconds)
GUMP_TIMEOUT = 2500
CRAFT_DELAY = 1800
MOVE_DELAY = 650

# 8-tile ring offsets around the player (clockwise starting North)
CIRCLE_OFFSETS = [
    (0, -1),   # North
    (1, -1),   # North-East
    (1, 0),    # East
    (1, 1),    # South-East
    (0, 1),    # South
    (-1, 1),   # South-West
    (-1, 0),   # West
    (-1, -1)   # North-West
]

drop_index = 0


def find_trash_barrel():
    """Finds a trash container within 2 tiles of the player."""
    trash_filter = Items.Filter()
    trash_filter.Enabled = True
    trash_filter.OnGround = True
    trash_filter.RangeMax = 2
    for item_id in TRASH_BARREL_IDS:
        trash_filter.Graphics.Add(item_id)

    barrels = Items.ApplyFilter(trash_filter)
    if barrels:
        return Items.Select(barrels, "Nearest")
    return None


def dispose_maps(trash_barrel):
    """Moves crafted maps to trash or in a circle on the ground without discarding blank maps."""
    global drop_index
    crafted_maps = Items.FindAllByID(CRAFTED_MAP_ID, -1, Player.Backpack.Serial, True)
    for m in crafted_maps:
        Items.WaitForProps(m, 1000)
        prop_text = Items.GetPropStringList(m)
        full_props = " ".join(prop_text).lower() if prop_text else ""

        if "blank" in full_props:
            continue

        if trash_barrel:
            Items.Move(m, trash_barrel, 1)
        else:
            dx, dy = CIRCLE_OFFSETS[drop_index % len(CIRCLE_OFFSETS)]
            target_x = Player.Position.X + dx
            target_y = Player.Position.Y + dy
            Items.MoveOnGround(m, 1, target_x, target_y, Player.Position.Z)
            drop_index += 1
        Misc.Pause(MOVE_DELAY)


def open_and_craft(current_skill):
    """Selects City Map (< 65.0) or World Map (>= 65.0) and crafts one."""
    if not Gumps.HasGump(CRAFT_GUMP_ID):
        pen = Items.FindByID(MAPMAKERS_PEN_ID, -1, Player.Backpack.Serial)
        if not pen:
            Misc.SendMessage("Out of Mapmaker's Pens! Stopping script.", 33)
            return False

        Items.UseItem(pen)
        if not Gumps.WaitForGump(CRAFT_GUMP_ID, GUMP_TIMEOUT):
            Misc.SendMessage("Timed out waiting for crafting gump.", 33)
            return True

    # Ensure the Maps category is active
    Gumps.SendAction(CRAFT_GUMP_ID, MAPS_CATEGORY_BUTTON_ID)
    if not Gumps.WaitForGump(CRAFT_GUMP_ID, GUMP_TIMEOUT):
        return True

    # Choose item button based on current real skill
    if current_skill >= WORLD_MAP_SKILL_THRESHOLD:
        button_id = WORLD_MAP_BUTTON_ID
    else:
        button_id = CITY_MAP_BUTTON_ID

    Gumps.SendAction(CRAFT_GUMP_ID, button_id)
    Misc.Pause(CRAFT_DELAY)
    return True


def main():
    Misc.SendMessage("Starting Cartography training to {:.1f}...".format(TARGET_SKILL), 68)
    trash_barrel = find_trash_barrel()

    if trash_barrel:
        Misc.SendMessage("Trash container detected. Maps will be trashed.", 68)
    else:
        Misc.SendMessage("No trash container in range. Maps will be dropped in a circle on the ground.", 53)

    switched_to_world = False

    while True:
        current_skill = Player.GetRealSkillValue("Cartography")
        if current_skill >= TARGET_SKILL:
            break

        if current_skill >= WORLD_MAP_SKILL_THRESHOLD and not switched_to_world:
            Misc.SendMessage("Reached {:.1f} skill — switching to World Maps.".format(current_skill), 68)
            switched_to_world = True

        dispose_maps(trash_barrel)

        if not open_and_craft(current_skill):
            break

        dispose_maps(trash_barrel)

        if Journal.Search("You do not have sufficient") or Journal.Search("You don't have enough"):
            Misc.SendMessage("Out of blank maps/scrolls! Stopping script.", 33)
            Journal.Clear()
            break

    dispose_maps(trash_barrel)
    if Gumps.HasGump(CRAFT_GUMP_ID):
        Gumps.CloseGump(CRAFT_GUMP_ID)

    final_skill = Player.GetRealSkillValue("Cartography")
    Misc.SendMessage("Script finished. Cartography skill is now {:.1f}.".format(final_skill), 68)


main()