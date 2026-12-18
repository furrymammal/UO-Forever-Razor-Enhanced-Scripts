# -*- coding: utf-8 -*-
# ==============================================================================
# UO Forever - Tabbed Personal Runebook Gump for Razor Enhanced (v10.0)
#   - Tracks Main Atlas position & Minimized Scroll position independently
#   - Minimized Scroll button stays always visible to toggle the Atlas
# ==============================================================================
import re
import traceback

# --- CONFIGURATION ---
SCAN_SUBCONTAINERS = True       # Set False to only scan top-level backpack
CLOSE_MAIN_AFTER_CAST = False   # Set True to hide the main Atlas after Recall/Gate
AUTO_ENTER_GATE = False         # Set True to auto-enter the gate you open
DEFAULT_MAIN_X = 150            # Fallback X for main Atlas
DEFAULT_MAIN_Y = 150            # Fallback Y for main Atlas
DEFAULT_MINI_X = 50             # Fallback X for minimized scroll widget
DEFAULT_MINI_Y = 50             # Fallback Y for minimized scroll widget
SCREEN_WIDTH = 1280             # Set to your game window width (e.g., 1280, 1920)
SCREEN_HEIGHT = 720             # Set to your game window height (e.g., 720, 1080)

# UO Forever Constants
RUNEBOOK_ITEM_ID = 0x22C5
RUNEBOOK_GUMP_ID = 1431013363
GATE_ITEM_ID = 0x0F6C
GATE_CONFIRM_GUMP_ID = 3716879466
MAIN_GUMP_ID = 987654321
MINI_GUMP_ID = 987654322


class RunebookData:
    def __init__(self, serial, name, hue, runes):
        self.serial = serial
        self.name = name
        self.hue = hue
        self.runes = runes


def get_saved_pos(prefix, default_x, default_y, gump_width, gump_height):
    """Loads saved X/Y coordinates for a specific gump prefix and clamps to screen."""
    x = default_x
    y = default_y
    key_x = "{0}_X".format(prefix)
    key_y = "{0}_Y".format(prefix)

    if Misc.CheckSharedValue(key_x):
        try:
            x = int(Misc.ReadSharedValue(key_x))
        except Exception:
            x = default_x
    if Misc.CheckSharedValue(key_y):
        try:
            y = int(Misc.ReadSharedValue(key_y))
        except Exception:
            y = default_y

    max_x = max(0, SCREEN_WIDTH - gump_width)
    max_y = max(0, SCREEN_HEIGHT - gump_height)
    x = max(0, min(x, max_x))
    y = max(0, min(y, max_y))
    return x, y


def save_pos(prefix, gd):
    """Saves X/Y coordinates for a specific gump prefix, ignoring invalid (0,0) values."""
    if gd is None:
        return
    try:
        gx = int(gd.x)
        gy = int(gd.y)
        if gx > 0 and gy > 0:
            Misc.SetSharedValue("{0}_X".format(prefix), gx)
            Misc.SetSharedValue("{0}_Y".format(prefix), gy)
    except Exception:
        pass


def sanitize_html(text):
    """Prevents < or > inside rune/book names from breaking UO HTML tags."""
    if not text:
        return ""
    clean = re.sub(r'<[^>]+>', '', str(text))
    clean = clean.replace("<", "(").replace(">", ")").strip()
    return clean


def is_ignored_item_label(text):
    """Filters out standard UO Forever item overhead labels like 'crafted by'."""
    low = text.lower().strip()
    if low in ("", "a runebook", "runebook", "exceptional", "blessed", "newbied"):
        return True
    if low.startswith("crafted by"):
        return True
    if low.startswith("[") and low.endswith("]") and "charges" in low:
        return True
    return False


def get_book_title_from_click(serial):
    """Single-clicks the runebook and extracts its custom title without charge counts."""
    Journal.Clear()
    Items.SingleClick(serial)
    Misc.Pause(250)
    lines = Journal.GetTextBySerial(serial)
    if lines:
        for line in list(lines):
            clean = sanitize_html(line)
            if is_ignored_item_label(clean):
                continue
            clean = re.sub(r'^(a\s+)?runebook[:\-\s]*', '', clean, flags=re.IGNORECASE).strip()
            clean = re.sub(r'[\[\(]?\s*\d+\s*charges?\s*[\]\)]?', '', clean, flags=re.IGNORECASE).strip()
            if clean and not is_ignored_item_label(clean):
                return clean
    return ""


def parse_runebook_gump(serial, fallback_index):
    """Opens a runebook, extracts its custom title and 16 rune names, then closes it."""
    book_name = get_book_title_from_click(serial)

    Gumps.CloseGump(RUNEBOOK_GUMP_ID)
    Misc.Pause(150)
    Items.UseItem(serial)

    if not Gumps.WaitForGump(RUNEBOOK_GUMP_ID, 3000):
        return (book_name or "Book #{0}".format(fallback_index)), ["Empty"] * 16

    raw_texts = []
    line_list = Gumps.LastGumpGetLineList()
    if line_list:
        raw_texts = list(line_list)

    if not raw_texts:
        gd = Gumps.GetGumpData(RUNEBOOK_GUMP_ID)
        if gd is not None and hasattr(gd, "gumpText") and gd.gumpText is not None:
            raw_texts = list(gd.gumpText)

    Gumps.CloseGump(RUNEBOOK_GUMP_ID)

    ignore_exact = {
        "charges:", "max charges:", "rename book", "set default",
        "drop rune", "recall", "gate travel", "sacred journey",
        "charges", "max charges"
    }

    extracted = []
    for entry in raw_texts:
        clean = sanitize_html(entry)
        low = clean.lower()
        if not clean or low in ignore_exact or clean.isdigit():
            continue
        if "\xb0" in clean and ("'n" in low or "'s" in low):
            continue
        extracted.append(clean)

    if not book_name:
        if len(extracted) > 16 and not is_ignored_item_label(extracted[16]):
            book_name = extracted[16]
        else:
            book_name = "Book #{0}".format(fallback_index)

    runes = extracted[:16]
    while len(runes) < 16:
        runes.append("Empty")

    return book_name, runes


def scan_backpack_runebooks():
    """Finds all runebooks in the player's backpack and caches their contents."""
    Player.HeadMessage(68, "Scanning runebooks...")
    depth = 1 if SCAN_SUBCONTAINERS else 0
    found_items = Items.FindAllByID(RUNEBOOK_ITEM_ID, -1, Player.Backpack.Serial, depth)

    books = []
    if found_items:
        for idx, item in enumerate(found_items, start=1):
            name, runes = parse_runebook_gump(item.Serial, idx)
            books.append(RunebookData(item.Serial, name, item.Hue, runes))
            Misc.Pause(150)

    Player.HeadMessage(68, "Loaded {0} runebook(s)!".format(len(books)))
    return books


def cast_from_runebook(book_serial, rune_index, is_recall=True):
    """Opens the target runebook and clicks the Recall or Gate button for the slot."""
    if is_recall and Player.Mana < 11:
        Player.HeadMessage(33, "Not enough mana to Recall! (Need 11)")
        return
    if not is_recall and Player.Mana < 50:
        Player.HeadMessage(33, "Not enough mana to Gate! (Need 50)")
        return

    button_id = (5 if is_recall else 6) + (rune_index * 6)

    Gumps.CloseGump(RUNEBOOK_GUMP_ID)
    Items.UseItem(book_serial)

    if Gumps.WaitForGump(RUNEBOOK_GUMP_ID, 3000):
        Gumps.SendAction(RUNEBOOK_GUMP_ID, button_id)
    else:
        Player.HeadMessage(33, "Failed to open runebook!")
        return

    if not is_recall and AUTO_ENTER_GATE:
        Misc.Pause(3200)
        gate = Items.FindByID(GATE_ITEM_ID, 0x0000, -1, 2, False)
        if gate:
            Items.UseItem(gate)
            if Gumps.WaitForGump(GATE_CONFIRM_GUMP_ID, 1500):
                Gumps.SendAction(GATE_CONFIRM_GUMP_ID, 1)


def draw_mini_gump():
    """Draws the always-visible minimized scroll widget at its own saved position."""
    Gumps.CloseGump(MINI_GUMP_ID)
    mini_w = 140
    mini_h = 46
    mx, my = get_saved_pos("Atlas_Mini", DEFAULT_MINI_X, DEFAULT_MINI_Y, mini_w, mini_h)

    gd = Gumps.CreateGump(movable=True)
    Gumps.AddPage(gd, 0)

    Gumps.AddBackground(gd, 0, 0, mini_w, mini_h, 9270)
    Gumps.AddImageTiled(gd, 5, 5, mini_w - 10, mini_h - 10, 2624)
    Gumps.AddItem(gd, 6, 10, 0x14ED)

    # Toggle button (ID: 999) opens or hides the main Atlas window
    Gumps.AddButton(gd, 44, 12, 4005, 4007, 999, 1, 0)
    Gumps.AddHtml(gd, 80, 13, 55, 22, '<BASEFONT COLOR="#FFD700" SIZE="4">Atlas</BASEFONT>', False, False)

    Gumps.SendGump(MINI_GUMP_ID, Player.Serial, mx, my, gd.gumpDefinition, gd.gumpStrings)


def draw_main_gump(books, active_book_idx=0):
    """Draws the full tabbed Rune Atlas window at its own saved position."""
    Gumps.CloseGump(MAIN_GUMP_ID)

    gd = Gumps.CreateGump(movable=True)
    Gumps.AddPage(gd, 0)

    tabs_per_row = 4
    tab_width = 135
    tab_height = 30
    tab_rows = max(1, (len(books) + tabs_per_row - 1) // tabs_per_row)

    gump_width = 560
    header_height = 46 + (tab_rows * (tab_height + 4))
    body_height = 360
    total_height = header_height + body_height + 35

    gx, gy = get_saved_pos("Atlas_Main", DEFAULT_MAIN_X, DEFAULT_MAIN_Y, gump_width, total_height)

    if not books:
        Gumps.AddBackground(gd, 0, 0, gump_width, 140, 9270)
        Gumps.AddImageTiled(gd, 6, 6, gump_width - 12, 128, 2624)
        Gumps.AddButton(gd, gump_width - 42, 14, 4017, 4019, 996, 1, 0)
        empty_books_html = '<BASEFONT COLOR="#FF6347" SIZE="4">No runebooks found in your backpack!</BASEFONT>'
        Gumps.AddHtml(gd, 30, 55, 480, 40, empty_books_html, False, False)
        Gumps.SendGump(MAIN_GUMP_ID, Player.Serial, gx, gy, gd.gumpDefinition, gd.gumpStrings)
        return

    if active_book_idx < 0 or active_book_idx >= len(books):
        active_book_idx = 0

    page_order = [active_book_idx] + [i for i in range(len(books)) if i != active_book_idx]
    book_to_page = {b_idx: (p_pos + 1) for p_pos, b_idx in enumerate(page_order)}

    for book_idx in page_order:
        current_book = books[book_idx]
        page_num = book_to_page[book_idx]
        Gumps.AddPage(gd, page_num)

        # Main Window Frame
        Gumps.AddBackground(gd, 0, 0, gump_width, total_height, 9270)
        Gumps.AddImageTiled(gd, 6, 6, gump_width - 12, total_height - 12, 2624)

        # Title Bar
        title_html = '<BASEFONT COLOR="#FFD700" SIZE="5">Personal Rune Atlas</BASEFONT>'
        Gumps.AddHtml(gd, 20, 14, 240, 28, title_html, False, False)

        # Rescan Button (buttonID=998)
        Gumps.AddButton(gd, gump_width - 235, 14, 4005, 4007, 998, 1, 0)
        rescan_html = '<BASEFONT COLOR="#87CEFA" SIZE="4">Rescan</BASEFONT>'
        Gumps.AddHtml(gd, gump_width - 200, 16, 60, 25, rescan_html, False, False)

        # Hide Button (buttonID=997) - closes only the main window; mini widget stays up
        Gumps.AddButton(gd, gump_width - 130, 14, 4014, 4016, 997, 1, 0)
        min_html = '<BASEFONT COLOR="#FFD700" SIZE="4">Hide</BASEFONT>'
        Gumps.AddHtml(gd, gump_width - 95, 16, 45, 25, min_html, False, False)

        # Close Script Button (buttonID=996) - exits the entire script
        Gumps.AddButton(gd, gump_width - 42, 14, 4017, 4019, 996, 1, 0)

        # Tabs
        for idx, book in enumerate(books):
            target_page = book_to_page[idx]
            row = idx // tabs_per_row
            col = idx % tabs_per_row
            tx = 15 + (col * (tab_width + 2))
            ty = 46 + (row * (tab_height + 4))

            is_active = (idx == book_idx)
            if is_active:
                Gumps.AddImageTiled(gd, tx, ty, tab_width, tab_height, 3600)
                Gumps.AddImageTiled(gd, tx, ty + tab_height - 3, tab_width, 3, 2501)
                text_color = "#FFD700"
            else:
                Gumps.AddImageTiled(gd, tx, ty, tab_width, tab_height, 9354)
                Gumps.AddImageTiled(gd, tx + 1, ty + 1, tab_width - 2, tab_height - 2, 2624)
                Gumps.AddButton(gd, tx, ty, 2445, 2445, 0, 0, target_page)
                Gumps.AddImageTiled(gd, tx + 1, ty + 1, tab_width - 2, tab_height - 2, 2624)
                text_color = "#E6E6E6"

            display_name = (book.name[:16] + "..") if len(book.name) > 18 else book.name
            tab_html = '<BASEFONT COLOR="{0}" SIZE="4">{1}</BASEFONT>'.format(text_color, display_name)
            Gumps.AddHtml(gd, tx + 10, ty + 6, tab_width - 14, 22, tab_html, False, False)

        content_y = header_height + 6
        Gumps.AddImageTiled(gd, 15, content_y - 6, gump_width - 30, 2, 9354)

        # 16 Rune Slots
        for slot in range(16):
            rune_name = current_book.runes[slot]
            is_empty = (rune_name.lower() == "empty")

            r_col = slot // 8
            r_row = slot % 8

            rx = 18 + (r_col * 268)
            ry = content_y + (r_row * 43)

            Gumps.AddImageTiled(gd, rx, ry, 258, 38, 9354)
            Gumps.AddImageTiled(gd, rx + 1, ry + 1, 256, 36, 2624)

            if is_empty:
                empty_slot_html = '<BASEFONT COLOR="#666666" SIZE="4">- Empty -</BASEFONT>'
                Gumps.AddHtml(gd, rx + 10, ry + 9, 160, 24, empty_slot_html, False, False)
            else:
                short_rune = (rune_name[:18] + "..") if len(rune_name) > 20 else rune_name
                rune_html = '<BASEFONT COLOR="#FFFFFF" SIZE="4">{0}</BASEFONT>'.format(short_rune)
                Gumps.AddHtml(gd, rx + 10, ry + 9, 160, 26, rune_html, False, False)

                recall_btn_id = 10000 + (book_idx * 100) + slot
                gate_btn_id = 20000 + (book_idx * 100) + slot

                Gumps.AddButton(gd, rx + 170, ry + 9, 2103, 2104, recall_btn_id, 1, 0)
                Gumps.AddHtml(gd, rx + 186, ry + 8, 25, 24, '<BASEFONT COLOR="#55FFFF" SIZE="4">R</BASEFONT>', False, False)

                Gumps.AddButton(gd, rx + 212, ry + 9, 2103, 2104, gate_btn_id, 1, 0)
                Gumps.AddHtml(gd, rx + 228, ry + 8, 25, 24, '<BASEFONT COLOR="#FF7755" SIZE="4">G</BASEFONT>', False, False)

        # Footer
        footer_y = total_height - 28
        footer_html = (
            '<BASEFONT COLOR="#BBBBBB" SIZE="4">'
            + 'Book: <FONT COLOR="#FFFFFF">{0}</FONT>   |   '.format(current_book.name)
            + '<FONT COLOR="#55FFFF">[R]</FONT> Recall   '
            + '<FONT COLOR="#FF7755">[G]</FONT> Gate Travel'
            + '</BASEFONT>'
        )
        Gumps.AddHtml(gd, 20, footer_y, 520, 24, footer_html, False, False)

    Gumps.SendGump(MAIN_GUMP_ID, Player.Serial, gx, gy, gd.gumpDefinition, gd.gumpStrings)


def main():
    try:
        books = scan_backpack_runebooks()
        last_book_idx = 0
        main_open = True

        # Always show the minimized scroll toggle, and open the main Atlas on start
        draw_mini_gump()
        draw_main_gump(books, last_book_idx)

        while Player.Connected:
            # --- 1. Check the always-visible Minimized Scroll gump ---
            mini_gd = Gumps.GetGumpData(MINI_GUMP_ID)
            if mini_gd is not None and mini_gd.buttonid != -1:
                m_btn = mini_gd.buttonid
                save_pos("Atlas_Mini", mini_gd)
                mini_gd.buttonid = -1

                if m_btn == 999:
                    if main_open:
                        main_open = False
                        Gumps.CloseGump(MAIN_GUMP_ID)
                    else:
                        main_open = True
                        draw_main_gump(books, last_book_idx)
                    # Redraw mini gump so it stays visible and responsive
                    draw_mini_gump()

            # --- 2. Check the Main Rune Atlas gump (only when open) ---
            if main_open:
                main_gd = Gumps.GetGumpData(MAIN_GUMP_ID)
                if main_gd is not None and main_gd.buttonid != -1:
                    btn = main_gd.buttonid
                    save_pos("Atlas_Main", main_gd)
                    main_gd.buttonid = -1

                    if btn == 996:
                        # Close button stops the entire script
                        Gumps.CloseGump(MAIN_GUMP_ID)
                        Gumps.CloseGump(MINI_GUMP_ID)
                        Player.HeadMessage(68, "Rune Atlas closed.")
                        break

                    elif btn == 997:
                        # Hide button closes only the main Atlas; mini scroll stays visible
                        main_open = False
                        Gumps.CloseGump(MAIN_GUMP_ID)

                    elif btn == 998:
                        books = scan_backpack_runebooks()
                        if last_book_idx >= len(books):
                            last_book_idx = 0
                        draw_main_gump(books, last_book_idx)

                    elif 10000 <= btn < 20000:
                        offset = btn - 10000
                        book_idx = offset // 100
                        slot = offset % 100
                        if 0 <= book_idx < len(books) and 0 <= slot < 16:
                            last_book_idx = book_idx
                            book = books[book_idx]
                            Player.HeadMessage(88, "Recalling to: {0}".format(book.runes[slot]))
                            cast_from_runebook(book.serial, slot, is_recall=True)
                            if CLOSE_MAIN_AFTER_CAST:
                                main_open = False
                                Gumps.CloseGump(MAIN_GUMP_ID)
                            else:
                                draw_main_gump(books, last_book_idx)

                    elif 20000 <= btn < 30000:
                        offset = btn - 20000
                        book_idx = offset // 100
                        slot = offset % 100
                        if 0 <= book_idx < len(books) and 0 <= slot < 16:
                            last_book_idx = book_idx
                            book = books[book_idx]
                            Player.HeadMessage(38, "Gating to: {0}".format(book.runes[slot]))
                            cast_from_runebook(book.serial, slot, is_recall=False)
                            if CLOSE_MAIN_AFTER_CAST:
                                main_open = False
                                Gumps.CloseGump(MAIN_GUMP_ID)
                            else:
                                draw_main_gump(books, last_book_idx)

            Misc.Pause(50)
    except Exception as e:
        if "being aborted" in str(e).lower():
            return
        Player.HeadMessage(33, "Atlas Error: {0}".format(str(e)))
        Misc.SendMessage(traceback.format_exc(), 33)


if __name__ == "__main__":
    main()