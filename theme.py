"""Shared colors, spacing and fonts for the J Church kiosk prototype."""
import customtkinter as ctk

# ---- Palette ---------------------------------------------------------------
HEADER = "#B98A70"        # warm tan header bar
HEADER_HOVER = "#A87A61"
HEADER_TEXT = "#FFFFFF"
PANEL = "#F7F2EE"         # main content panel (soft cream)
CARD = "#FFFFFF"
TEXT = "#241C17"
MUTED = "#6F625A"
ACCENT = "#9A5B38"        # brown, matches the cross
ACCENT_HOVER = "#7E4929"
ACCENT_SOFT = "#F1E4DB"   # tinted backgrounds / hover on outline buttons
BORDER = "#D9CCC3"
SOFT_BORDER = "#E8DED7"
HASHTAG = "#0A8FB8"       # readable cyan (was too bright on white)
SUCCESS = "#3E8E5A"
DANGER = "#B3402F"
DANGER_HOVER = "#8E3022"
NOTICE_BG = "#FFF7E0"
NOTICE_BORDER = "#EBD18A"
INFO = "#2F6FB5"
WARN = "#C77F1A"

HEADER_H = 72

# ---- Spacing (keeps every page on the same rhythm) --------------------------
PAGE_X = 44               # left/right padding of page content
CARD_X = 28               # left/right padding inside cards

FONTS: dict = {}


def init_fonts() -> None:
    """Create fonts. Must be called AFTER the root window exists."""
    fam = "Segoe UI"  # falls back to a system sans-serif on macOS / Linux
    FONTS.update(
        logo=ctk.CTkFont(family=fam, size=26, weight="bold"),
        kiosk=ctk.CTkFont(family=fam, size=14),
        nav=ctk.CTkFont(family=fam, size=17, weight="bold"),
        h1=ctk.CTkFont(family=fam, size=30, weight="bold"),
        h2=ctk.CTkFont(family=fam, size=20, weight="bold"),
        h3=ctk.CTkFont(family=fam, size=16, weight="bold"),
        body=ctk.CTkFont(family=fam, size=16),
        small=ctk.CTkFont(family=fam, size=14),
        tiny=ctk.CTkFont(family=fam, size=13),
        bold=ctk.CTkFont(family=fam, size=16, weight="bold"),
        code=ctk.CTkFont(family="Courier New", size=38, weight="bold"),
        button=ctk.CTkFont(family=fam, size=16, weight="bold"),
    )
