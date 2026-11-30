"""J Church Kiosk - frontend-only hackathon prototype (CustomTkinter).

Run:  python main.py
Keys: F11 toggles fullscreen (kiosk mode), Esc leaves fullscreen.
"""
from pathlib import Path
import tkinter as tk

import customtkinter as ctk
from PIL import Image, ImageTk

import store
import theme
import time

from pages.admin_dashboard import AdminDashboardPage
from pages.admin_login import AdminLoginPage
from pages.assistance import AssistancePage
from pages.contact import ContactPage
from pages.how_it_works import HowItWorksPage
from pages.landing import LandingPage
from pages.prayer import PrayerPage
from ui import Logo

BG_PATH = Path(__file__).parent / "assets" / "bgchurch.jpg"

NAV = [("home", "Home"), ("prayer", "Prayer"), ("assistance", "Assistance"),
       ("how", "How it works"), ("contact", "Contact Us")]


def cover(img: Image.Image, w: int, h: int) -> Image.Image:
    """Resize + center-crop an image so it fully covers w x h."""
    iw, ih = img.size
    scale = max(w / iw, h / ih)
    nw, nh = int(iw * scale) + 1, int(ih * scale) + 1
    img = img.resize((nw, nh), Image.LANCZOS)
    left, top = (nw - w) // 2, (nh - h) // 2
    return img.crop((left, top, left + w, top + h))


class App(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        ctk.set_appearance_mode("light")
        theme.init_fonts()
        store.seed()
        store.seed_admin_demo()
        self.admin_logged_in = False
        self._logo_clicks: list[float] = []

        self.title("J Church Community Kiosk")
        self.geometry("1100x720")
        self.minsize(900, 620)
        self.configure(fg_color="#2B1B10")

        # ---- Background image (behind everything) -------------------------
        self._bg_src = Image.open(BG_PATH).convert("RGB")
        self._bg_photo = None
        self._resize_job = None
        self._last_size = (0, 0)
        self._bg_label = tk.Label(self, bd=0, highlightthickness=0, bg="#2B1B10")
        self._bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        self._build_header()
        self._build_pages()
        self._bg_label.lower()

        self.bind("<Configure>", self._on_configure)
        self.bind("<F11>", lambda _e: self.attributes("-fullscreen",
                                                       not self.attributes("-fullscreen")))
        self.bind("<Escape>", lambda _e: self.attributes("-fullscreen", False))
        # Hidden admin entry points (desktop stand-in for an unlisted URL)
        for seq in ("<Control-Shift-A>", "<Control-Shift-a>"):
            self.bind(seq, lambda _e: self.show("admin_login"))

        self.show("home")

    # ---------------------------------------------------------------------
    def _build_header(self) -> None:
        bar = ctk.CTkFrame(self, fg_color=theme.HEADER, corner_radius=0, height=theme.HEADER_H)
        bar.grid(row=0, column=0, sticky="ew")
        bar.grid_propagate(False)
        bar.columnconfigure(3, weight=1)
        bar.rowconfigure(0, weight=1)

        logo = Logo(bar, 48)
        logo.grid(row=0, column=0, padx=(8, 10))
        logo.bind("<Button-1>", self._on_logo_click)  # 5 quick taps -> admin login
        ctk.CTkLabel(bar, text="J Church", font=theme.FONTS["logo"],
                     text_color=theme.HEADER_TEXT).grid(row=0, column=1)
        ctk.CTkLabel(bar, text="Community Kiosk", font=theme.FONTS["kiosk"],
                     text_color="#F6EAE2").grid(row=0, column=2, padx=(12, 0), pady=(6, 0))

        self.admin_badge = ctk.CTkLabel(bar, text="  Admin mode  ", font=theme.FONTS["small"],
                                        text_color="#FFFFFF", fg_color=theme.DANGER,
                                        corner_radius=13, height=28)
        self.admin_badge.grid(row=0, column=3, padx=12, sticky="w")
        self.admin_badge.grid_remove()

        nav = ctk.CTkFrame(bar, fg_color="transparent")
        nav.grid(row=0, column=4, padx=(0, 12))
        self.nav_buttons: dict[str, ctk.CTkButton] = {}
        for key, label in NAV:
            btn = ctk.CTkButton(nav, text=label, font=theme.FONTS["nav"], width=84, height=42,
                                fg_color="transparent", hover_color=theme.HEADER_HOVER,
                                text_color=theme.HEADER_TEXT, corner_radius=21,
                                command=lambda k=key: self.show(k))
            btn.pack(side="left", padx=2)
            self.nav_buttons[key] = btn

    def _build_pages(self) -> None:
        self.pages = {
            "home": LandingPage(self, self),
            "prayer": PrayerPage(self, self),
            "assistance": AssistancePage(self, self),
            "how": HowItWorksPage(self, self),
            "contact": ContactPage(self, self),
            "admin_login": AdminLoginPage(self, self),
            "admin": AdminDashboardPage(self, self),
        }
        self.current: str | None = None

    def show(self, name: str) -> None:
        if name == "admin" and not self.admin_logged_in:
            name = "admin_login"  # guard: dashboard needs a login
        if self.current:
            self.pages[self.current].grid_remove()
        page = self.pages[name]
        page.grid(row=1, column=0, sticky="nsew", padx=28, pady=(18, 28))
        self.current = name
        for key, btn in self.nav_buttons.items():
            active = key == name
            btn.configure(fg_color="#FFFFFF" if active else "transparent",
                          text_color=theme.ACCENT if active else theme.HEADER_TEXT,
                          hover_color="#FFFFFF" if active else theme.HEADER_HOVER)
        if self.admin_logged_in:
            self.admin_badge.grid()
        else:
            self.admin_badge.grid_remove()
        if hasattr(page, "on_show"):
            page.on_show()

    def _on_logo_click(self, _event) -> None:
        now = time.time()
        self._logo_clicks = [t for t in self._logo_clicks if now - t < 3.0] + [now]
        if len(self._logo_clicks) >= 5:
            self._logo_clicks.clear()
            self.show("admin" if self.admin_logged_in else "admin_login")

    # ---------------------------------------------------------------------
    def _on_configure(self, event) -> None:
        if event.widget is not self:
            return
        if self._resize_job:
            self.after_cancel(self._resize_job)
        self._resize_job = self.after(80, self._redraw_bg)

    def _redraw_bg(self) -> None:
        self._resize_job = None
        w, h = self.winfo_width(), self.winfo_height()
        if w < 50 or h < 50 or (w, h) == self._last_size:
            return
        self._last_size = (w, h)
        self._bg_photo = ImageTk.PhotoImage(cover(self._bg_src, w, h))
        self._bg_label.configure(image=self._bg_photo)


if __name__ == "__main__":
    App().mainloop()
