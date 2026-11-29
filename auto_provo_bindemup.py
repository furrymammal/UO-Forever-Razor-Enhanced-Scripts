# ------------------------------------------------------------------------------
# CONFIGURATION & STATE
# ------------------------------------------------------------------------------
SEARCH_RANGE = 12
LOOP_DELAY = 1000  # Scan rate in ms
SKILL_COOLDOWN = 10000  # UO standard bard skill timer in ms (10s)

# Priority Map Drop Ranking for TARGET_SPEC:
TARGET_SPEC = [
    # --- Priority 1: Level 7 / Top Tier Paragon Drops & High Bosses ---
    {"name": "Defiled Blood Elemental", "id": 0x009F, "priority": 1},
    {"name": "Ancient Shadow Wyrm", "id": 0x002D, "priority": 1},
    {"name": "Shadow Wyrm", "id": 0x00AB, "priority": 1},
    {"name": "Skeletal Dragon", "id": 0x0068, "priority": 1},
    {"name": "Succubus", "id": 0x0095, "priority": 1},
    {"name": "Revenant Lion", "id": 0x00F1, "priority": 1},
    {"name": "Werewolf", "id": 0x00B5, "priority": 1},

    # --- Priority 2: Level 6 Maps (Ingeniously Drawn) ---
    {"name": "Ancient Wyrm", "id": 0x002E, "priority": 2},
    {"name": "Balron", "id": 0x000A, "priority": 2},
    {"name": "Greater Dragon", "id": 0x000C, "priority": 2},
    {"name": "Poison Elemental", "id": 0x000D, "priority": 2},
    {"name": "Titan", "id": 0x004C, "priority": 2},
    {"name": "Rotting Corpse", "id": 0x009B, "priority": 2},
    {"name": "Ancient Lich", "id": 0x004E, "priority": 2},

    # --- Priority 3: Level 5 Maps (Deviously Drawn) ---
    {"name": "Blood Elemental", "id": 0x009F, "priority": 3},
    {"name": "Elder Gazer", "id": 0x0016, "priority": 3},
    {"name": "Daemon", "id": 0x0009, "priority": 3},
    {"name": "Lich Lord", "id": 0x0032, "priority": 3},
    {"name": "Ogre Mage", "id": 0x0001, "priority": 3},
    {"name": "Magma Elemental", "id": 0x0010, "priority": 3},
    {"name": "Deep Water Elemental", "id": 0x0010, "priority": 3},

    # --- Priority 4: Level 4 Maps (Cleverly Drawn) ---
    {"name": "Dread Spider", "id": 0x00B7, "priority": 4},
    {"name": "Ogre Lord", "id": 0x0001, "priority": 4},
    {"name": "Arctic Ogre Lord", "id": 0x0001, "priority": 4},
    {"name": "Arch Ice Fiend", "id": 0x002B, "priority": 4},
    {"name": "Terathan Avenger", "id": 0x0098, "priority": 4},

    # --- Priority 5: Level 3 Maps (Adeptly Drawn) ---
    {"name": "Air Elemental", "id": 0x000D, "priority": 5},
    {"name": "Fire Elemental", "id": 0x000F, "priority": 5},
    {"name": "Lich", "id": 0x0018, "priority": 5},
    {"name": "Dragon", "id": 0x000C, "priority": 5},
    {"name": "Drake", "id": 0x003C, "priority": 5},
    {"name": "Efreet", "id": 0x0083, "priority": 5},
    {"name": "Ice Fiend", "id": 0x002B, "priority": 5},

    # --- Priority 6: Level 2 Maps (Expertly Drawn) ---
    {"name": "Earth Elemental", "id": 0x000E, "priority": 6},
    {"name": "Deep Earth Elemental", "id": 0x000E, "priority": 6},
    {"name": "Gazer", "id": 0x0016, "priority": 6},
    {"name": "Gargoyle", "id": 0x0004, "priority": 6},
    {"name": "Hell Hound", "id": 0x0062, "priority": 6},
    {"name": "Orc Mage", "id": 0x0007, "priority": 6},
    {"name": "Cyclops", "id": 0x004B, "priority": 6},
    {"name": "Mummy", "id": 0x009A, "priority": 6}
]

provoked_pairs = {}

# ------------------------------------------------------------------------------
# HELPER FUNCTIONS
# ------------------------------------------------------------------------------
def get_instrument():
    """Finds an instrument in player's backpack using Items.FindByID."""
    if not Player.Backpack:
        return None
        
    instruments = [0x2805, 0x0EB1, 0x0EB2, 0x0EB3, 0x0E9C, 0x0E9D, 0x0E9E]
    for item_id in instruments:
        item = Items.FindByID(item_id, -1, Player.Backpack.Serial, True)
        if item:
            return item
    return None

def get_distance(mob):
    """Calculates Manhattan distance to Player using position coordinates."""
    if not mob or not mob.Position:
        return 99
    return abs(mob.Position.X - Player.Position.X) + abs(mob.Position.Y - Player.Position.Y)

def is_mobile_valid(serial):
    """Verifies that a mobile serial exists in memory, is alive (Hits > 0), and in range."""
    mob = Mobiles.FindBySerial(serial)
    if not mob:
        return False
    if mob.Hits <= 0:
        return False
    if get_distance(mob) > (SEARCH_RANGE + 4):
        return False
    return True

def clean_expired_pairs():
    """Validates tracked serials and removes pairs if either mob died or vanished."""
    to_remove = []
    for source_serial, target_serial in list(provoked_pairs.items()):
        if not is_mobile_valid(source_serial) or not is_mobile_valid(target_serial):
            to_remove.append(source_serial)

    for serial in to_remove:
        if serial in provoked_pairs:
            del provoked_pairs[serial]

def get_target_priority(mob):
    for spec in TARGET_SPEC:
        if mob.Name and spec["name"].lower() in mob.Name.lower():
            return spec["priority"]
    for spec in TARGET_SPEC:
        if mob.Body == spec["id"]:
            return spec["priority"]
    return 99

def get_valid_targets():
    fil = Mobiles.Filter()
    fil.Enabled = True
    fil.RangeMax = SEARCH_RANGE
    fil.IsHuman = False
    fil.Friend = False

    candidates = Mobiles.ApplyFilter(fil)
    valid_targets = []

    target_ids = [spec["id"] for spec in TARGET_SPEC]
    target_names = [spec["name"].lower() for spec in TARGET_SPEC]

    Player.HeadMessage(88, f"Filter sees {len(candidates)} total mobiles")

    for mob in candidates:
        if mob.Serial == Player.Serial or mob.IsHuman or mob.Hits <= 0:
            continue
        
        Player.HeadMessage(53, f"Mob: '{mob.Name}' | Body: {hex(mob.Body)}")
        
        mob_name_lower = mob.Name.lower() if mob.Name else ""
        
        id_match = mob.Body in target_ids
        name_match = any(t_name in mob_name_lower for t_name in target_names)
        
        if id_match or name_match:
            if mob.Serial in provoked_pairs or mob.Serial in provoked_pairs.values():
                Player.HeadMessage(38, f"Skip: {mob.Name} already provoked")
            else:
                valid_targets.append(mob)

    # Sort using custom coordinate distance function
    valid_targets.sort(key=lambda m: (get_target_priority(m), get_distance(m)))
    return valid_targets

def check_journal_result():
    fail_1 = Journal.Search("You play poorly, failing to induce anger.")
    fail_2 = Journal.Search("Your music fails to incite anger.")
    success_1 = Journal.Search("You successfully provoke")
    success_2 = Journal.Search("and provoke them to fight!")
    wait_msg = Journal.Search("You must wait to perform another action.")

    if fail_1 or fail_2:
        Player.HeadMessage(38, "Journal: Provocation Failed!")
        return "FAILURE"
    elif success_1 or success_2:
        Player.HeadMessage(68, "Journal: Provocation Successful!")
        return "SUCCESS"
    elif wait_msg:
        Player.HeadMessage(43, "Journal: Skill Timer Wait")
        return "WAIT"
    
    Player.HeadMessage(43, "Journal: No matching message found")
    return "UNKNOWN"

def execute_provocation(mob1, mob2):
    instrument = get_instrument()
    if not instrument:
        Player.HeadMessage(38, "ERROR: No instrument found!")
        return False

    Journal.Clear()
    Target.Cancel()
    Player.UseSkill("Provocation")
    
    if not Target.WaitForTarget(2000, False):
        Player.HeadMessage(38, "DEBUG: Timeout waiting for 1st target cursor")
        return False

    Target.TargetExecute(mob1.Serial)
    
    if not Target.WaitForTarget(2000, False):
        Player.HeadMessage(38, "DEBUG: Timeout waiting for 2nd target cursor")
        return False

    Target.TargetExecute(mob2.Serial)
    
    Misc.Pause(600)
    result = check_journal_result()

    if result == "SUCCESS":
        provoked_pairs[mob1.Serial] = mob2.Serial
        provoked_pairs[mob2.Serial] = mob1.Serial
        return True
    
    return False

# ------------------------------------------------------------------------------
# MAIN LOOP
# ------------------------------------------------------------------------------
def main():
    Player.HeadMessage(68, "Starting Diagnostic Auto-Provoke Macro...")
    
    if not get_instrument():
        Player.HeadMessage(38, "ERROR: No Bard Instrument Found!")
        return

    while not Player.IsGhost:
        clean_expired_pairs()
        targets = get_valid_targets()

        if len(targets) >= 2:
            mob1 = targets[0]
            mob2 = targets[1]
            
            Player.HeadMessage(68, f"Targeting: {mob1.Name} -> {mob2.Name}")
            execute_provocation(mob1, mob2)
            Misc.Pause(SKILL_COOLDOWN)
        else:
            Player.HeadMessage(43, f"Waiting... {len(targets)} matching targets found")
            Misc.Pause(LOOP_DELAY)

main()