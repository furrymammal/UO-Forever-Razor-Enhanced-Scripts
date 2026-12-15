# -*- coding: utf-8 -*-
# ==============================================================================
# UO Forever - Tabbed Personal Runebook Gump for Razor Enhanced (v9.0)
# ==============================================================================
import re
import traceback

# --- CONFIGURATION ---
SCAN_SUBCONTAINERS = True       # Set False to only scan top-level backpack
CLOSE_GUMP_AFTER_CAST = False   # Set True to close gump after clicking Recall/Gate
AUTO_ENTER_GATE = False         # Set True to auto-enter the gate you open
GUMP_X = 150                    # Initial X screen position
GUMP_Y = 150                    # Initial Y screen position

# UO Forever Constants
RUNEBOOK_ITEM_ID = 0x22C5
RUNEBOOK_GUMP_ID = 1431013363
GATE_ITEM_ID = 0x0F6C
GATE_CONFIRM_GUMP_ID = 3716879466
CUSTOM_GUMP_ID = 987654321
MINIMIZED_PAGE = 99


class RunebookData:
    def __init__(self, serial, name, hue, runes):
        self.serial = serial
        self.name = name
        self.hue = hue
        self.runes = runes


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


def draw_gump(books):
    """
    Builds a single multi-page gump where:
      - Page 0: Empty (so Page 99 minimized scroll has no giant background behind it)
      - Pages 1..N: Expanded Rune Atlas pages (one per runebook)
      - Page 99: Compact Minimized Scroll widget (instant native client switch!)
    """
    Gumps.CloseGump(CUSTOM_GUMP_ID)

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

    if not books:
        Gumps.AddBackground(gd, 0, 0, gump_width, 140, 9270)
        Gumps.AddImageTiled(gd, 6, 6, gump_width - 12, 128, 2624)
        Gumps.AddButton(gd, gump_width - 42, 14, 4017, 4019, 996, 1, 0)
        empty_books_html = '<BASEFONT COLOR="#FF6347" SIZE="4">No runebooks found in your backpack!</BASEFONT>'
        Gumps.AddHtml(gd, 30, 55, 480, 40, empty_books_html, False, False)
        Gumps.SendGump(CUSTOM_GUMP_ID, Player.Serial, GUMP_X, GUMP_Y, gd.gumpDefinition, gd.gumpStrings)
        return

    # --- EXPANDED PAGES (Page 1..N) ---
    for book_idx, current_book in enumerate(books):
        page_num = book_idx + 1
        Gumps.AddPage(gd, page_num)

        # Main Window Frame
        Gumps.AddBackground(gd, 0, 0, gump_width, total_height, 9270)
        Gumps.AddImageTiled(gd, 6, 6, gump_width - 12, total_height - 12, 2624)

        # Title Bar
        title_html = '<BASEFONT COLOR="#FFD700" SIZE="5">Personal Rune Atlas</BASEFONT>'
        Gumps.AddHtml(gd, 20, 14, 240, 28, title_html, False, False)

        # Rescan Button (buttonType=1, buttonID=998)
        Gumps.AddButton(gd, gump_width - 235, 14, 4005, 4007, 998, 1, 0)
        rescan_html = '<BASEFONT COLOR="#87CEFA" SIZE="4">Rescan</BASEFONT>'
        Gumps.AddHtml(gd, gump_width - 200, 16, 60, 25, rescan_html, False, False)

        # Minimize Button -> Native switch to Page 99 (buttonType=0, param=MINIMIZED_PAGE)
        Gumps.AddButton(gd, gump_width - 130, 14, 4014, 4016, 0, 0, MINIMIZED_PAGE)
        min_html = '<BASEFONT COLOR="#FFD700" SIZE="4">Hide</BASEFONT>'
        Gumps.AddHtml(gd, gump_width - 95, 16, 45, 25, min_html, False, False)

        # Close Button (buttonType=1, buttonID=996)
        Gumps.AddButton(gd, gump_width - 42, 14, 4017, 4019, 996, 1, 0)

        # Draw All Tabs (highlighting current_book)
        for idx, book in enumerate(books):
            target_page = idx + 1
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

        # Draw the 16 rune slots for this book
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

        # Footer showing active book name
        footer_y = total_height - 28
        footer_html = (
            '<BASEFONT COLOR="#BBBBBB" SIZE="4">'
            + 'Book: <FONT COLOR="#FFFFFF">{0}</FONT>   |   '.format(current_book.name)
            + '<FONT COLOR="#55FFFF">[R]</FONT> Recall   '
            + '<FONT COLOR="#FF7755">[G]</FONT> Gate Travel'
            + '</BASEFONT>'
        )
        Gumps.AddHtml(gd, 20, footer_y, 520, 24, footer_html, False, False)

    # --- PAGE 99: COMPACT MINIMIZED SCROLL VIEW ---
    Gumps.AddPage(gd, MINIMIZED_PAGE)
    Gumps.AddBackground(gd, 0, 0, 140, 46, 9270)
    Gumps.AddImageTiled(gd, 5, 5, 130, 36, 2624)
    # Item art 0x14ED (5357 = scroll) + clickable expand button (buttonType=0, param=1)
    Gumps.AddItem(gd, 6, 10, 0x14ED)
    Gumps.AddButton(gd, 44, 12, 4005, 4007, 0, 0, 1)
    Gumps.AddHtml(gd, 80, 13, 55, 22, '<BASEFONT COLOR="#FFD700" SIZE="4">Atlas</BASEFONT>', False, False)

    Gumps.SendGump(CUSTOM_GUMP_ID, Player.Serial, GUMP_X, GUMP_Y, gd.gumpDefinition, gd.gumpStrings)


def main():
    try:
        books = scan_backpack_runebooks()
        draw_gump(books)

        while Player.Connected:
            if Gumps.WaitForGump(CUSTOM_GUMP_ID, 250):
                gd = Gumps.GetGumpData(CUSTOM_GUMP_ID)
                btn = gd.buttonid if gd is not None else -1

                if gd is not None:
                    gd.buttonid = -1

                if btn == 996:
                    Gumps.CloseGump(CUSTOM_GUMP_ID)
                    Player.HeadMessage(68, "Rune Atlas closed.")
                    break

                elif btn == 998:
                    books = scan_backpack_runebooks()
                    draw_gump(books)

                elif 10000 <= btn < 20000:
                    offset = btn - 10000
                    book_idx = offset // 100
                    slot = offset % 100
                    if 0 <= book_idx < len(books) and 0 <= slot < 16:
                        book = books[book_idx]
                        Player.HeadMessage(88, "Recalling to: {0}".format(book.runes[slot]))
                        cast_from_runebook(book.serial, slot, is_recall=True)
                        if CLOSE_GUMP_AFTER_CAST:
                            Gumps.CloseGump(CUSTOM_GUMP_ID)
                            break
                        draw_gump(books)

                elif 20000 <= btn < 30000:
                    offset = btn - 20000
                    book_idx = offset // 100
                    slot = offset % 100
                    if 0 <= book_idx < len(books) and 0 <= slot < 16:
                        book = books[book_idx]
                        Player.HeadMessage(38, "Gating to: {0}".format(book.runes[slot]))
                        cast_from_runebook(book.serial, slot, is_recall=False)
                        if CLOSE_GUMP_AFTER_CAST:
                            Gumps.CloseGump(CUSTOM_GUMP_ID)
                            break
                        draw_gump(books)

            Misc.Pause(50)
    except Exception as e:
        Player.HeadMessage(33, "Atlas Error: {0}".format(str(e)))
        Misc.SendMessage(traceback.format_exc(), 33)


if __name__ == "__main__":
    main()