# Target container serial
DEST_BAG = 0x42240331

# Standard Ultima Online Reagent Graphic IDs
REAGENTS = [
    0x0F7A,  # Black Pearl
    0x0F7B,  # Blood Moss
    0x0F84,  # Garlic
    0x0F85,  # Ginseng
    0x0F86,  # Mandrake Root
    0x0F88,  # Nightshade
    0x0F8C,  # Sulfurous Ash
    0x0F8D,  # Spider's Silk
]

def move_reagents():
    Misc.SendMessage("Starting reagent transfer...", 68)

    # Verify destination bag exists/is accessible
    if not Items.FindBySerial(DEST_BAG):
        Misc.SendMessage("Error: Destination bag 0x42240331 not found!", 33)
        return

    # Loop through each reagent type and move all matching stacks in backpack
    for reg_id in REAGENTS:
        found_stacks = Items.FindAllByID(reg_id, -1, Player.Backpack.Serial, False)
        
        for item in found_stacks:
            # Avoid trying to move items already inside the destination bag
            if item.Container == DEST_BAG:
                continue
                
            Items.Move(item, DEST_BAG, 0)  # 0 = move entire stack
            Misc.Pause(650)

    Misc.SendMessage("Reagent transfer complete!", 68)

move_reagents()