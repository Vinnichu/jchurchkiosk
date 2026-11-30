"""Hidden admin login (demo only - hardcoded credentials in store.py)."""
import customtkinter as ctk

import store
import theme
from theme import FONTS
from ui import ghost_button, primary_button


class AdminLoginPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=theme.PANEL, corner_radius=14, border_width=1,
                         border_color=theme.BORDER)
        self.app = app

        card = ctk.CTkFrame(self, fg_color=theme.CARD, corner_radius=16, border_width=1,
                            border_color=theme.SOFT_BORDER)
        card.place(relx=0.5, rely=0.45, anchor="center")

        ctk.CTkLabel(card, text="Admin Login", font=FONTS["h1"], text_color=theme.TEXT
                     ).pack(padx=60, pady=(32, 2))
        ctk.CTkLabel(card, text="For authorized church staff only", font=FONTS["small"],
                     text_color=theme.MUTED).pack(pady=(0, 18))

        self.user = ctk.CTkEntry(card, placeholder_text="Username", width=320, height=44,
                                 font=FONTS["body"], corner_radius=8, border_color=theme.BORDER)
        self.user.pack(padx=40, pady=6)
        self.pw = ctk.CTkEntry(card, placeholder_text="Password", show="•", width=320,
                               height=44, font=FONTS["body"], corner_radius=8,
                               border_color=theme.BORDER)
        self.pw.pack(padx=40, pady=6)
        self.user.bind("<Return>", lambda _e: self.pw.focus())
        self.pw.bind("<Return>", lambda _e: self._login())

        self.error = ctk.CTkLabel(card, text="", font=FONTS["small"], text_color=theme.DANGER)
        self.error.pack(pady=(6, 0))

        primary_button(card, "Log in", self._login, 320).pack(padx=40, pady=(10, 8))
        ghost_button(card, "Cancel", lambda: app.show("home"), 320).pack(padx=40, pady=(0, 14))

        ctk.CTkLabel(card, text="Demo login: admin / demo123", font=FONTS["tiny"],
                     text_color=theme.MUTED).pack(pady=(0, 26))

    def on_show(self) -> None:
        self.user.delete(0, "end")
        self.pw.delete(0, "end")
        self.error.configure(text="")
        self.user.focus()

    def _login(self) -> None:
        if store.check_admin(self.user.get(), self.pw.get()):
            self.app.admin_logged_in = True
            self.app.show("admin")
        else:
            self.error.configure(text="That username or password is not correct.")
            self.pw.delete(0, "end")
