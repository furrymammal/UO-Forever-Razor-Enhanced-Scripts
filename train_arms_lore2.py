# Train Arms Lore for UO Forever (Target Prompt Version)

SKILL_NAME = "Arms Lore"
SKILL_CAP = 100.0
SKILL_DELAY_MS = 1000  # 10.5 seconds

def train_arms_lore():
    Player.HeadMessage(68, "Target the weapon or armor you want to train Arms Lore on:")
    target_serial = Target.PromptTarget()
    
    if target_serial == -1:
        Player.HeadMessage(33, "No target selected. Stopping script.")
        return

    target_item = Items.FindBySerial(target_serial)
    if not target_item:
        Player.HeadMessage(33, "Invalid item selected. Stopping script.")
        return

    Player.HeadMessage(68, f"Starting Arms Lore training on: {target_item.Name}")

    while Player.GetSkillValue(SKILL_NAME) < SKILL_CAP:
        if Player.IsGhost:
            Player.HeadMessage(33, "You are a ghost. Stopping script.")
            break

        # Verify the item still exists
        if Items.FindBySerial(target_serial) is None:
            Player.HeadMessage(33, "Target item no longer found! Stopping.")
            break

        Target.Cancel()
        Misc.Pause(200)

        Player.UseSkill(SKILL_NAME)
        Target.WaitForTarget(2000, False)
        Target.TargetExecute(target_serial)

        Misc.Pause(SKILL_DELAY_MS)

    if Player.GetSkillValue(SKILL_NAME) >= SKILL_CAP:
        Player.HeadMessage(68, "Arms Lore has reached 100.0!")

train_arms_lore()