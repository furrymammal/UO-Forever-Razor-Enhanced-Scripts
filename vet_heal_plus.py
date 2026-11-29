# Unified UO Forever Pet Bandage Healer & Timer
from System.Collections.Generic import List
import sys
import time

# Add the serials of pets you want to heal
petList = [
    0x002B996D,  # Falcor
    0x0007DC3D,  # Steve
    0x000E7D0D,  # Artax
    0x002433DA,  # Sebastian
    0x001278C7,  # birdie
    0x0003604C,  # a dung beetle
    0x0002191A,  # squirt
    0x0016A03D,  # buffpony77
    0x0010AC32,  # crab
    0x00144250,  # scorpion a
    0x0010D172,  # scorpion b
    0x001847E6,  # scorpion c
    0x0004BE8C,  # Stetson
    0x001E2E8C   # a giant beetle
]

# Settings
BANDAGE_ID = 0x0E21
HEAL_RANGE = 2           # UO Forever Vet range is 2 tiles
HP_THRESHOLD = 23        # Out of 25 (~92% HP). Increase to 24 to top off sooner.
MAX_BANDAGE_TIME = 12.0  # Failsafe max seconds
MAX_SAVE_WAIT = 30.0     # Failsafe max seconds to wait for a world save
OVERHEAD_TIMER = True
MSG_COLOR = 63

# Completion messages that immediately end the bandage cooldown
DONE_MESSAGES = [
    'You finish applying the bandages.',
    'You heal what little damage your patient had.',
    'You apply the bandages, but they barely help.',
    'That being is not damaged!',
    'You have cured the target of all poisons!',
    'You are unable to resurrect your patient.',
    'You are able to resurrect your patient',
    'You are able to resurrect the creature.',
    'You fail to resurrect the creature.',
    'You did not stay close enough to heal your patient!',
    'Target cannot be seen.',
    'You cannot reach that.'
]

if Player.GetRealSkillValue('Veterinary') < 80:
    Misc.SendMessage('Not enough vet skill, stopping', 33)
    sys.exit()

def system_journal_contains(phrases):
    lines = Journal.GetTextByType('System')
    if not lines:
        return False
    # Check newest lines first
    for i in range(len(lines) - 1, -1, -1):
        line = lines[i]
        for p in phrases:
            if p in line:
                return True
    return False

def wait_for_world_save():
    # Returns the number of seconds spent paused in a world save (0.0 if none)
    if system_journal_contains(['The world is saving, please wait.']):
        save_start = time.time()
        Misc.SendMessage('Pausing for world save', 33)
        Journal.Clear()

        while True:
            if system_journal_contains(['World save complete.', 'World save complete']):
                break
            if time.time() - save_start >= MAX_SAVE_WAIT:
                break
            Misc.Pause(250)

        Journal.Clear()
        Misc.SendMessage('World save complete resuming', 33)
        return time.time() - save_start
    return 0.0

def get_best_pet_to_heal():
    poisoned_pets = []
    injured_pets = []

    for serial in petList:
        pet = Mobiles.FindBySerial(serial)
        if not pet or pet.Hits <= 0:
            continue
        if not Player.InRangeMobile(pet, HEAL_RANGE):
            continue

        if pet.Poisoned:
            poisoned_pets.append(pet)
        elif pet.Hits < HP_THRESHOLD:
            injured_pets.append(pet)

    if poisoned_pets:
        poisoned_pets.sort(key=lambda p: p.Hits)
        return poisoned_pets[0]

    if injured_pets:
        injured_pets.sort(key=lambda p: p.Hits)
        return injured_pets[0]

    return None

def run_bandage_timer(bandage_start, already_busy=False):
    last_second_shown = 0
    timed_out = False

    while True:
        # Offset bandage_start by any world save pause so timer stays accurate
        save_duration = wait_for_world_save()
        if save_duration > 0:
            bandage_start += save_duration

        elapsed = time.time() - bandage_start

        current_sec = int(elapsed)
        if OVERHEAD_TIMER and current_sec > last_second_shown:
            last_second_shown = current_sec
            Player.HeadMessage(MSG_COLOR, 'Bandage: %is' % current_sec)

        if system_journal_contains(DONE_MESSAGES):
            break

        if elapsed >= MAX_BANDAGE_TIME:
            timed_out = True
            break

        Misc.Pause(100)

    total_time = time.time() - bandage_start
    Journal.Clear()

    if OVERHEAD_TIMER:
        if timed_out:
            Player.HeadMessage(MSG_COLOR, 'Bandage Ready (Timeout: %.1fs)' % total_time)
        elif already_busy:
            Player.HeadMessage(MSG_COLOR, 'Bandage Ready (Resynced)')
        else:
            Player.HeadMessage(MSG_COLOR, 'Bandage Ready (Last: %.1fs)' % total_time)

def apply_bandage_to_pet(target_pet):
    if Target.HasTarget():
        Target.Cancel()

    Journal.Clear()
    Misc.SendMessage("Healing " + target_pet.Name, MSG_COLOR)
    Items.UseItemByID(BANDAGE_ID, -1)

    if not Target.WaitForTarget(800, False):
        if system_journal_contains(['Your hands are still busy applying other bandages.']):
            run_bandage_timer(time.time(), already_busy=True)
        return

    Target.TargetExecute(target_pet)

    # Wait up to 1.2s for the server to confirm bandage started, busy, or failed
    wait_start = time.time()
    while time.time() - wait_start < 1.2:
        save_duration = wait_for_world_save()
        if save_duration > 0:
            wait_start += save_duration

        if system_journal_contains(['You begin applying the bandages.']):
            run_bandage_timer(time.time(), already_busy=False)
            return
        if system_journal_contains(['Your hands are still busy applying other bandages.']):
            run_bandage_timer(time.time(), already_busy=True)
            return
        if system_journal_contains(DONE_MESSAGES):
            Journal.Clear()
            return
        Misc.Pause(50)

# Startup confirmation so you know the script is running
Journal.Clear()
Misc.SendMessage('Pet Healer & Bandage Timer Active', MSG_COLOR)

while True:
    if Player.IsGhost:
        while Player.IsGhost:
            Misc.Pause(250)

    wait_for_world_save()

    # Also catch manual bandages (e.g., if you bandage yourself via hotkey)
    if system_journal_contains(['You begin applying the bandages.']):
        run_bandage_timer(time.time(), already_busy=False)

    if Player.Visible:
        pet_to_heal = get_best_pet_to_heal()
        if pet_to_heal:
            apply_bandage_to_pet(pet_to_heal)

    Misc.Pause(50)