"""Home: anonymous posting area + community feed."""
import re

import customtkinter as ctk

import store
import theme
from theme import FONTS
from ui import Avatar, CharCounter, primary_button

_TAG = re.compile(r"#\w+")


class PostCard(ctk.CTkFrame):
    def __init__(self, master, post: dict):
        super().__init__(master, fg_color=theme.CARD, corner_radius=12, border_width=1,
                         border_color=theme.SOFT_BORDER)
        self.columnconfigure(1, weight=1)

        Avatar(self).grid(row=0, column=0, rowspan=4, padx=(16, 12), pady=(14, 0), sticky="n")

        top = ctk.CTkFrame(self, fg_color="transparent")
        top.grid(row=0, column=1, sticky="ew", padx=(0, 16), pady=(14, 0))
        ctk.CTkLabel(top, text="Anonymous", font=FONTS["h3"], text_color=theme.TEXT).pack(side="left")
        ctk.CTkLabel(top, text=post["time"].strftime("%b %d, %I:%M %p"), font=FONTS["small"],
                     text_color=theme.MUTED).pack(side="right")

        body = post["body"]
        tags = _TAG.findall(body)
        clean = re.sub(r"[ \t]*#\w+", "", body).strip()

        row = 1
        if post["title"]:
            self.title_lbl = ctk.CTkLabel(self, text=post["title"], font=FONTS["bold"],
                                          text_color=theme.TEXT, anchor="w", justify="left",
                                          wraplength=600)
            self.title_lbl.grid(row=row, column=1, sticky="w", pady=(6, 0), padx=(0, 16))
            row += 1
        else:
            self.title_lbl = None

        self.body_lbl = ctk.CTkLabel(self, text=clean, font=FONTS["body"], text_color=theme.TEXT,
                                     anchor="w", justify="left", wraplength=600)
        self.body_lbl.grid(row=row, column=1, sticky="w", pady=(6, 0), padx=(0, 16))
        row += 1

        if tags:
            ctk.CTkLabel(self, text=" ".join(tags), font=FONTS["body"], text_color=theme.HASHTAG,
                         anchor="w").grid(row=row, column=1, sticky="w", pady=(6, 0))
            row += 1
        ctk.CTkLabel(self, text="", height=10).grid(row=row, column=1)

        self._wrap = 600
        self.bind("<Configure>", self._on_resize)

    def _on_resize(self, event) -> None:
        wrap = max(220, event.width - 120)
        if abs(wrap - self._wrap) > 4:
            self._wrap = wrap
            self.body_lbl.configure(wraplength=wrap)
            if self.title_lbl:
                self.title_lbl.configure(wraplength=wrap)


class LandingPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=theme.PANEL, corner_radius=14, border_width=1,
                         border_color=theme.BORDER)
        self.app = app
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        # ---- Composer ------------------------------------------------------
        box = ctk.CTkFrame(self, fg_color=theme.CARD, corner_radius=14, border_width=1,
                           border_color=theme.SOFT_BORDER)
        box.grid(row=0, column=0, sticky="ew", padx=22, pady=(22, 6))
        box.columnconfigure(1, weight=1)

        Avatar(box, 44).grid(row=0, column=0, rowspan=3, padx=(18, 12), pady=16, sticky="n")
        ctk.CTkLabel(box, text="Share with the community", font=FONTS["h3"],
                     text_color=theme.TEXT, anchor="w"
                     ).grid(row=0, column=1, sticky="w", padx=(0, 18), pady=(16, 0))
        ctk.CTkLabel(box, text="A blessing, a thought or a verse. Add #hashtags if you like. "
                               "Please leave out names and contact details.",
                     font=FONTS["small"], text_color=theme.MUTED, anchor="w", justify="left",
                     wraplength=700).grid(row=1, column=1, sticky="w", padx=(0, 18), pady=(0, 8))

        fields = ctk.CTkFrame(box, fg_color="transparent")
        fields.grid(row=2, column=1, sticky="ew", padx=(0, 18))
        fields.columnconfigure(0, weight=1)
        self.title_entry = ctk.CTkEntry(fields, placeholder_text="Title (optional)",
                                        font=FONTS["body"], height=38, corner_radius=8,
                                        border_color=theme.BORDER)
        self.title_entry.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        self.body = ctk.CTkTextbox(fields, height=80, font=FONTS["body"], corner_radius=8,
                                   border_width=1, border_color=theme.BORDER, wrap="word")
        self.body.grid(row=1, column=0, sticky="ew")

        bottom = ctk.CTkFrame(box, fg_color="transparent")
        bottom.grid(row=3, column=0, columnspan=2, sticky="ew", padx=18, pady=(10, 16))
        bottom.columnconfigure(0, weight=1)
        self.counter_lbl = ctk.CTkLabel(bottom, text="", font=FONTS["tiny"], anchor="e")
        self.counter_lbl.grid(row=0, column=0, sticky="e", padx=14)
        primary_button(bottom, "Post anonymously", self._post, 190).grid(row=0, column=1)
        self.counter = CharCounter(self.body, self.counter_lbl, store.MAX_POST)

        self.error = ctk.CTkLabel(self, text="", font=FONTS["small"], text_color=theme.DANGER,
                                  anchor="w")
        self.error.grid(row=1, column=0, sticky="w", padx=30)

        # ---- Feed ----------------------------------------------------------
        self.feed = ctk.CTkScrollableFrame(self, fg_color=theme.PANEL, corner_radius=0,
                                           label_text="Community feed", label_font=FONTS["h2"],
                                           label_text_color=theme.TEXT, label_fg_color=theme.PANEL,
                                           label_anchor="w")
        self.feed.grid(row=2, column=0, sticky="nsew", padx=14, pady=(0, 14))
        self.feed.columnconfigure(0, weight=1)
        self.refresh()

    # ---------------------------------------------------------------------
    def on_show(self) -> None:
        self.refresh()

    def refresh(self) -> None:
        for child in self.feed.winfo_children():
            child.destroy()
        if not store.POSTS:
            ctk.CTkLabel(self.feed, text="Nothing here yet. Be the first to share a blessing.",
                         font=FONTS["body"], text_color=theme.MUTED).grid(row=0, column=0, pady=30)
            return
        for i, post in enumerate(store.POSTS):
            PostCard(self.feed, post).grid(row=i, column=0, sticky="ew", padx=8, pady=7)

    def _post(self) -> None:
        title = self.title_entry.get().strip()
        body = self.body.get("1.0", "end").strip()
        if len(body) < 3:
            return self._err("Please write something to share first.")
        if len(body) > store.MAX_POST:
            return self._err(f"Your post is too long. Please keep it under {store.MAX_POST} characters.")
        pii = store.find_pii(title + " " + body)
        if pii:
            return self._err(f"Your post seems to include {pii}. To keep you anonymous, "
                             "please remove it and try again.")
        store.add_post(title, body)
        self.title_entry.delete(0, "end")
        self.body.delete("1.0", "end")
        self.counter.update()
        self._err("")
        self.refresh()
        try:
            self.feed._parent_canvas.yview_moveto(0)
        except Exception:
            pass

    def _err(self, msg: str) -> None:
        self.error.configure(text=msg)
