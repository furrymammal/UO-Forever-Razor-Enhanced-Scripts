

SCAN_RANGE = 12

def is_monster(mobile):
    if mobile.Serial == RazorEnhanced.Player.Serial:
        return False

    if RazorEnhanced.Party.IsMember(mobile.Serial) or mobile.IsRenamable:
        return False

    if mobile.Notoriety in [3, 4, 5, 6]:
        return False if mobile.IsHumanoid and mobile.IsPlayer else True

    return False

def main():
    seen_serials = set()

    initial_filter = RazorEnhanced.Mobiles.Filter()
    initial_filter.RangeMax = SCAN_RANGE
    initial_monsters = RazorEnhanced.Mobiles.ApplyFilter(initial_filter)
    
    for mob in initial_monsters:
        if is_monster(mob):
            seen_serials.add(mob.Serial)

    RazorEnhanced.Misc.SendMessage("Monster alert script started...", 63)

    while RazorEnhanced.Player.Connected:
        scan_filter = RazorEnhanced.Mobiles.Filter()
        scan_filter.RangeMax = SCAN_RANGE
        nearby_mobiles = RazorEnhanced.Mobiles.ApplyFilter(scan_filter)

        for mob in nearby_mobiles:
            if mob.Serial not in seen_serials and is_monster(mob):
                seen_serials.add(mob.Serial)
                RazorEnhanced.Party.Chat("uh oh!")
                RazorEnhanced.Misc.SendMessage(f"Alerted party to new monster: {mob.Name}", 33)
                RazorEnhanced.Misc.Pause(1000)

        RazorEnhanced.Misc.Pause(250)

main()