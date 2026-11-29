import json
import re
import time
from System.Collections.Generic import List

# Standard UO Shield Graphic/ItemID list
SHIELD_GRAPHICS = [
    0x1B72,  # Bronze Shield
    0x1B73,  # Buckler
    0x1B74,  # Kite Shield (Metal)
    0x1B76,  # Heater Shield
    0x1B78,  # Tear Kite Shield (Wooden)
    0x1B7A,  # Wooden Shield
    0x1B7B   # Metal Shield
]

# Base recovery delays (in milliseconds)
DEFAULT_DELAY = 1600
LEARN_STEP_MS = 500          # Delay added each time a spell is disturbed
MAX_DELAY_MS = 6500          # High enough for Circle 8 spells with 0 FC
ACTION_DELAY = 650           # Delay between unequipping an item and equipping shield
TARGET_POPUP_GRACE = 400     # Buffer after cast timer for server target reticle to open
POST_TARGET_BUFFER = 300     # Buffer after clicking a target before equipping shield

# Bumped storage key so old low timings don't overwrite the new Resurrection defaults
STORAGE_KEY = "AutoShield_LearnedDelays_v2"

# Seed dictionary with realistic Circle 6-8 cast + target buffer timings
INITIAL_DELAYS = {
    "An Corp": 3800,           # Resurrection (slow cast + delayed target reticle)
    "Vas Corp Por": 3200,      # Energy Vortex
    "Vas Rel Por": 3200,       # Gate Travel
    "Kal Vas Xen Corp": 3400,  # Summon Daemon
    "An Lor Xen": 2200,        # Invisibility
    "Kal Vas Flam": 2400,      # Flame Strike
    "Corp Por": 2100,          # Energy Bolt
    "In Vas Mani": 2200,       # Greater Heal
    "An Ex Por": 2200          # Magic Lock / Dispel Field
}

def now_ms():
    return int(time.time() * 1000)

def load_learned_delays():
    """Loads saved spell delays from Razor Enhanced SharedValues."""
    if Misc.CheckSharedValue(STORAGE_KEY):
        try:
            raw_data = Misc.ReadSharedValue(STORAGE_KEY)
            saved = json.loads(raw_data)
            merged = INITIAL_DELAYS.copy()
            merged.update(saved)
            return merged
        except Exception:
            pass
    return INITIAL_DELAYS.copy()

def save_learned_delays(delays_dict):
    """Persists learned spell delays to Razor Enhanced SharedValues."""
    try:
        Misc.SetSharedValue(STORAGE_KEY, json.dumps(delays_dict))
    except Exception as e:
        Misc.SendMessage("Failed to save learned delays: " + str(e), 33)

def find_shield_in_pack():
    for itemid in SHIELD_GRAPHICS:
        shield = Items.FindByID(itemid, -1, Player.Backpack.Serial, -1, True)
        if shield:
            return shield
    return None

def get_recent_entries(since_ms):
    """Safely copies journal entries since a timestamp without index lookups."""
    try:
        raw_entries = Journal.GetJournalEntry(since_ms)
        if raw_entries is None:
            return []
        return [e for e in raw_entries if e is not None]
    except Exception:
        return []

def detect_cast_words(since_ms):
    """
    Scans recent journal entries for Words of Power without using index lookups.
    """
    entries = get_recent_entries(since_ms)
    found_mantra = "UNKNOWN"

    for entry in entries:
        text = getattr(entry, "Text", None)
        if not text:
            continue

        name = getattr(entry, "Name", "")
        entry_type = getattr(entry, "Type", "")

        if name == Player.Name or entry_type == "Spell":
            cleaned = text.strip()
            if re.match(r"^[A-Za-z\s]+$", cleaned) and len(cleaned) >= 4:
                found_mantra = cleaned

    return found_mantra

def was_disturbed(since_ms):
    """Checks only entries created after the shield equip attempt."""
    entries = get_recent_entries(since_ms)
    for entry in entries:
        text = getattr(entry, "Text", None)
        if text and "concentration is disturbed" in text.lower():
            return True
    return False

def wait_for_cast_and_target(delay_ms):
    """
    Waits out the spell cast duration while watching for a target reticle.
    Once a reticle opens, holds indefinitely until the player targets someone/something.
    """
    elapsed = 0
    step = 50
    saw_target = False

    # 1. Wait through cast duration, breaking early if target cursor appears
    while elapsed < delay_ms:
        if Target.HasTarget():
            saw_target = True
            break
        Misc.Pause(step)
        elapsed += step

    # 2. Grace period for server latency between cast completion and target reticle packet
    if not saw_target:
        grace_elapsed = 0
        while grace_elapsed < TARGET_POPUP_GRACE:
            if Target.HasTarget():
                saw_target = True
                break
            Misc.Pause(step)
            grace_elapsed += step

    # 3. Hold as long as the player has the target reticle open (e.g., picking dead player)
    if Target.HasTarget() or saw_target:
        while Target.HasTarget():
            Misc.Pause(50)
        # Brief pause after clicking target so server processes the target packet first
        Misc.Pause(POST_TARGET_BUFFER)

def clear_hands_for_shield():
    """Moves any non-shield item in LeftHand into the backpack."""
    left_item = Player.GetItemOnLayer('LeftHand')
    if left_item and left_item.ItemID not in SHIELD_GRAPHICS:
        Player.HeadMessage(55, "Unequipping hand item...")
        Items.Move(left_item.Serial, Player.Backpack.Serial, 1)
        Misc.Pause(ACTION_DELAY)

def main():
    learned_delays = load_learned_delays()
    Player.HeadMessage(68, "Smart Shield Active (" + str(len(learned_delays)) + " spells tracked)")

    while not Player.IsGhost:
        # Do NOT swap gear while hidden/invisible
        if not Player.Visible:
            Misc.Pause(250)
            continue

        equipped_left = Player.GetItemOnLayer('LeftHand')

        # Trigger when shield is missing (e.g., unequipped to cast or pot)
        if not equipped_left or equipped_left.ItemID not in SHIELD_GRAPHICS:
            cast_window_start = now_ms() - 1500

            # 1. Brief buffer so Words of Power hit the journal
            Misc.Pause(250)

            # 2. Identify what spell is being cast
            mantra = detect_cast_words(cast_window_start)
            if mantra not in learned_delays:
                learned_delays[mantra] = DEFAULT_DELAY
                save_learned_delays(learned_delays)

            delay = learned_delays[mantra]

            # 3. Wait for cast completion + target reticle selection
            wait_for_cast_and_target(delay)

            # 4. Equip the shield if still visible and no target cursor is active
            if Player.Visible and not Target.HasTarget():
                shield_to_equip = find_shield_in_pack()

                if shield_to_equip:
                    clear_hands_for_shield()

                    equip_check_start = now_ms() - 100
                    Player.HeadMessage(68, "Equipping Shield...")
                    Player.EquipItem(shield_to_equip.Serial)
                    Misc.Pause(ACTION_DELAY)

                    # 5. LEARNING CHECK: Did equipping the shield ruin the spell?
                    if was_disturbed(equip_check_start):
                        new_delay = min(delay + LEARN_STEP_MS, MAX_DELAY_MS)
                        learned_delays[mantra] = new_delay
                        save_learned_delays(learned_delays)

                        Player.HeadMessage(33, "Disturbed! Learned [" + mantra + "] -> " + str(new_delay) + "ms")
                else:
                    Misc.Pause(1000)

        Misc.Pause(100)

main()