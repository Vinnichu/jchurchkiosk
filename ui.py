"""Small reusable widgets shared by every page."""
import tkinter as tk

import customtkinter as ctk

import theme
from theme import FONTS


class Avatar(tk.Canvas):
    """Anonymous user icon (soft circle with a person silhouette)."""

    def __init__(self, master, size: int = 46, bg: str = theme.CARD):
        super().__init__(master, width=size, height=size, bg=bg, highlightthickness=0, bd=0)
        self.create_oval(1, 1, size - 1, size - 1, fill=theme.ACCENT_SOFT, outline="")
        c = size / 2
        self.create_oval(c - size * 0.16, size * 0.20, c + size * 0.16, size * 0.52,
                         fill=theme.ACCENT, outline="")
        self.create_arc(size * 0.24, size * 0.58, size * 0.76, size * 1.10,
                        start=0, extent=180, fill=theme.ACCENT, outline="")


class Logo(tk.Canvas):
    """White circle with a brown cross."""

    def __init__(self, master, size: int = 48, bg: str = theme.HEADER):
        super().__init__(master, width=size, height=size, bg=bg, highlightthickness=0, bd=0)
        self.create_oval(1, 1, size - 1, size - 1, fill="#FFFFFF", outline="")
        s = size / 48
        self.create_rectangle(21 * s, 9 * s, 27 * s, 39 * s, fill=theme.ACCENT, outline="")
        self.create_rectangle(14 * s, 17 * s, 34 * s, 23 * s, fill=theme.ACCENT, outline="")


# ---- Layout helpers ----------------------------------------------------------
def page_heading(parent, title: str, subtitle: str | None = None) -> None:
    ctk.CTkLabel(parent, text=title, font=FONTS["h1"], text_color=theme.TEXT,
                 anchor="w").pack(fill="x", padx=theme.PAGE_X, pady=(24, 2))
    if subtitle:
        ctk.CTkLabel(parent, text=subtitle, font=FONTS["body"], text_color=theme.MUTED,
                     anchor="w", justify="left", wraplength=820
                     ).pack(fill="x", padx=theme.PAGE_X, pady=(0, 8))


def form_card(parent) -> ctk.CTkFrame:
    card = ctk.CTkFrame(parent, fg_color=theme.CARD, corner_radius=14, border_width=1,
                        border_color=theme.SOFT_BORDER)
    card.pack(fill="x", padx=theme.PAGE_X, pady=(10, 28))
    return card


def field_label(parent, text: str, hint: str | None = None) -> None:
    ctk.CTkLabel(parent, text=text, font=FONTS["bold"], text_color=theme.TEXT,
                 anchor="w").pack(fill="x", padx=theme.CARD_X, pady=(20, 0))
    if hint:
        ctk.CTkLabel(parent, text=hint, font=FONTS["small"], text_color=theme.MUTED,
                     anchor="w").pack(fill="x", padx=theme.CARD_X)


def notice(parent, text: str, top: int = 22) -> ctk.CTkFrame:
    box = ctk.CTkFrame(parent, fg_color=theme.NOTICE_BG, border_width=1,
                       border_color=theme.NOTICE_BORDER, corner_radius=10)
    box.pack(fill="x", padx=theme.CARD_X, pady=(top, 0))
    ctk.CTkLabel(box, text=text, font=FONTS["small"], text_color=theme.TEXT, anchor="w",
                 justify="left", wraplength=780).pack(fill="x", padx=14, pady=12)
    return box


def error_label(parent) -> ctk.CTkLabel:
    lbl = ctk.CTkLabel(parent, text="", font=FONTS["small"], text_color=theme.DANGER,
                       anchor="w", justify="left", wraplength=780)
    lbl.pack(fill="x", padx=theme.CARD_X, pady=(10, 0))
    return lbl


# ---- Inputs ------------------------------------------------------------------
def styled_menu(parent, values: list[str]) -> ctk.CTkOptionMenu:
    menu = ctk.CTkOptionMenu(parent, values=values, font=FONTS["body"],
                             dropdown_font=FONTS["body"], height=42, corner_radius=8,
                             fg_color=theme.CARD, text_color=theme.TEXT,
                             button_color=theme.ACCENT, button_hover_color=theme.ACCENT_HOVER,
                             dropdown_fg_color=theme.CARD, dropdown_text_color=theme.TEXT,
                             dropdown_hover_color=theme.ACCENT_SOFT, anchor="w")
    menu.pack(fill="x", padx=theme.CARD_X, pady=(8, 0))
    return menu


def styled_segmented(parent, values: list[str], default: str) -> ctk.CTkSegmentedButton:
    seg = ctk.CTkSegmentedButton(
        parent, values=values, font=FONTS["body"], height=42,
        selected_color=theme.ACCENT, selected_hover_color=theme.ACCENT_HOVER,
        unselected_color=theme.ACCENT_SOFT, unselected_hover_color="#E6D3C7",
        text_color=theme.TEXT)
    seg.set(default)
    seg.pack(fill="x", padx=theme.CARD_X, pady=(8, 0))
    return seg


def styled_entry(parent, placeholder: str = "") -> ctk.CTkEntry:
    entry = ctk.CTkEntry(parent, placeholder_text=placeholder, font=FONTS["body"], height=42,
                         corner_radius=8, border_color=theme.BORDER, fg_color=theme.CARD,
                         text_color=theme.TEXT)
    entry.pack(fill="x", padx=theme.CARD_X, pady=(8, 0))
    return entry


def styled_textbox(parent, height: int) -> ctk.CTkTextbox:
    tb = ctk.CTkTextbox(parent, height=height, font=FONTS["body"], border_width=1,
                        border_color=theme.BORDER, corner_radius=8, wrap="word",
                        fg_color=theme.CARD, text_color=theme.TEXT)
    tb.pack(fill="x", padx=theme.CARD_X, pady=(8, 0))
    return tb


def consent_block(parent, app) -> ctk.CTkCheckBox:
    """Consent checkbox + link to the privacy notice (shared by both forms)."""
    box = ctk.CTkCheckBox(
        parent, text="I understand this is anonymous and I agree to the Data Privacy Notice.",
        font=FONTS["small"], text_color=theme.TEXT, fg_color=theme.ACCENT,
        hover_color=theme.ACCENT_HOVER, border_color=theme.MUTED)
    box.pack(anchor="w", padx=theme.CARD_X, pady=(24, 0))
    ctk.CTkButton(parent, text="Read the Data Privacy Notice", font=FONTS["small"],
                  fg_color="transparent", hover=False, text_color=theme.ACCENT, anchor="w",
                  height=24, width=10, command=lambda: app.show("how")
                  ).pack(anchor="w", padx=theme.CARD_X + 32)
    return box


# ---- Buttons -----------------------------------------------------------------
def primary_button(parent, text: str, command, width: int = 170) -> ctk.CTkButton:
    return ctk.CTkButton(parent, text=text, command=command, width=width, height=46,
                         font=FONTS["button"], fg_color=theme.ACCENT,
                         hover_color=theme.ACCENT_HOVER, text_color="#FFFFFF", corner_radius=23)


def ghost_button(parent, text: str, command, width: int = 120) -> ctk.CTkButton:
    return ctk.CTkButton(parent, text=text, command=command, width=width, height=46,
                         font=FONTS["button"], fg_color="transparent",
                         hover_color=theme.ACCENT_SOFT, text_color=theme.ACCENT,
                         border_width=2, border_color=theme.ACCENT, corner_radius=23)


class CharCounter:
    """Binds a CTkTextbox to a 'n / max' label."""

    def __init__(self, textbox: ctk.CTkTextbox, label: ctk.CTkLabel, limit: int):
        self.tb, self.label, self.limit = textbox, label, limit
        textbox.bind("<KeyRelease>", lambda _e: self.update())
        self.update()

    def update(self) -> None:
        n = len(self.tb.get("1.0", "end").strip())
        self.label.configure(text=f"{n} / {self.limit}",
                             text_color=theme.DANGER if n > self.limit else theme.MUTED)


def counter_label(parent) -> ctk.CTkLabel:
    lbl = ctk.CTkLabel(parent, text="", font=FONTS["tiny"], anchor="e")
    lbl.pack(fill="x", padx=theme.CARD_X + 2, pady=(2, 0))
    return lbl


class SuccessView(ctk.CTkFrame):
    """Shown after a form is submitted: confirmation + anonymous reference code."""

    def __init__(self, master, title: str, message: str, on_again, again_text: str, on_home,
                 on_contact=None):
        super().__init__(master, fg_color=theme.PANEL, corner_radius=0)
        card = ctk.CTkFrame(self, fg_color=theme.CARD, corner_radius=16, border_width=1,
                            border_color=theme.SOFT_BORDER)
        card.pack(padx=60, pady=50, fill="x")
        ctk.CTkLabel(card, text="✓", width=72, height=72, corner_radius=36,
                     fg_color=theme.SUCCESS, text_color="#FFFFFF",
                     font=ctk.CTkFont(size=38, weight="bold")).pack(pady=(32, 0))
        ctk.CTkLabel(card, text=title, font=FONTS["h1"], text_color=theme.TEXT
                     ).pack(pady=(14, 6))
        ctk.CTkLabel(card, text=message, font=FONTS["body"], text_color=theme.MUTED,
                     wraplength=620, justify="center").pack(padx=30)

        code_box = ctk.CTkFrame(card, fg_color=theme.ACCENT_SOFT, corner_radius=12)
        code_box.pack(pady=(24, 0), padx=30)
        ctk.CTkLabel(code_box, text="Your reference code", font=FONTS["small"],
                     text_color=theme.MUTED).pack(padx=50, pady=(14, 0))
        self.code_label = ctk.CTkLabel(code_box, text="", font=FONTS["code"],
                                       text_color=theme.ACCENT)
        self.code_label.pack(padx=50, pady=(0, 14))

        ctk.CTkLabel(card, text="Please save this code and keep it private. It is the only way "
                                "to follow up, because we do not know who you are.",
                     font=FONTS["small"], text_color=theme.MUTED, wraplength=560,
                     justify="center").pack(pady=(14, 20))
        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(pady=(0, 12 if on_contact else 32))
        primary_button(row, again_text, on_again, 200).pack(side="left", padx=6)
        ghost_button(row, "Back to Home", on_home, 160).pack(side="left", padx=6)
        if on_contact:
            ctk.CTkButton(card, text="Need a follow-up later? Go to Contact Us",
                          font=FONTS["small"], fg_color="transparent", hover=False,
                          text_color=theme.ACCENT, height=28, command=on_contact
                          ).pack(pady=(0, 24))

    def set_code(self, code: str) -> None:
        self.code_label.configure(text=code)
