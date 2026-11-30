"""Admin dashboard: see prayers, assistance requests and feed posts."""
import customtkinter as ctk

import store
import theme
from theme import FONTS
from ui import ghost_button

URGENCY_COLORS = {"Urgent": theme.DANGER, "Soon": theme.WARN, "Can wait": "#7A7A7A"}
STATUS_COLORS = {"New": theme.INFO, "Prayed": theme.SUCCESS, "Accepted": theme.SUCCESS,
                 "In progress": theme.WARN, "Resolved": theme.SUCCESS, "Done": theme.SUCCESS}


def badge(parent, text: str, color: str) -> ctk.CTkLabel:
    return ctk.CTkLabel(parent, text=f" {text} ", font=FONTS["tiny"], text_color="#FFFFFF",
                        fg_color=color, corner_radius=8, height=22)


class AdminDashboardPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=theme.PANEL, corner_radius=14, border_width=1,
                         border_color=theme.BORDER)
        self.app = app
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        # ---- Top bar -------------------------------------------------------
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=26, pady=(22, 6))
        top.columnconfigure(1, weight=1)
        ctk.CTkLabel(top, text="Admin Dashboard", font=FONTS["h1"], text_color=theme.TEXT
                     ).grid(row=0, column=0, sticky="w")
        ghost_button(top, "Refresh", self.refresh, 100).grid(row=0, column=2, padx=6)
        ghost_button(top, "Log out", self._logout, 100).grid(row=0, column=3)

        # ---- Stats ---------------------------------------------------------
        self.stats = ctk.CTkFrame(self, fg_color="transparent")
        self.stats.grid(row=1, column=0, sticky="ew", padx=26, pady=(0, 8))

        # ---- Tabs ----------------------------------------------------------
        self.tabs = ctk.CTkTabview(
            self, fg_color=theme.PANEL, segmented_button_selected_color=theme.ACCENT,
            segmented_button_selected_hover_color=theme.ACCENT_HOVER,
            segmented_button_unselected_color=theme.ACCENT_SOFT,
            segmented_button_unselected_hover_color="#E6D3C7", text_color=theme.TEXT)
        self.tabs.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 16))
        self.t_prayers = self.tabs.add("Prayer requests")
        self.t_assist = self.tabs.add("Assistance requests")
        self.t_follow = self.tabs.add("Follow-ups")
        self.t_posts = self.tabs.add("Community posts")
        self.lists = {}
        self.searches: dict = {}
        builders = {self.t_prayers: (self._build_prayers, "Search by code, topic, request or contact number"),
                    self.t_assist: (self._build_assistance, "Search by code, type, details, name or contact number"),
                    self.t_follow: (self._build_followups, "Search by reference code, message or contact number")}
        for tab in (self.t_prayers, self.t_assist, self.t_follow, self.t_posts):
            tab.columnconfigure(0, weight=1)
            searchable = tab in builders
            list_row = 1 if searchable else 0
            tab.rowconfigure(list_row, weight=1)
            if searchable:
                self._build_search_bar(tab, *builders[tab])
            sf = ctk.CTkScrollableFrame(tab, fg_color=theme.PANEL, corner_radius=0)
            sf.grid(row=list_row, column=0, sticky="nsew")
            sf.columnconfigure(0, weight=1)
            self.lists[tab] = sf

    # ---- search (prayers, assistance, follow-ups) -----------------------
    def _build_search_bar(self, tab, rebuild, placeholder: str) -> None:
        bar = ctk.CTkFrame(tab, fg_color="transparent")
        bar.grid(row=0, column=0, sticky="ew", padx=6, pady=(4, 8))
        bar.columnconfigure(0, weight=1)
        entry = ctk.CTkEntry(bar, placeholder_text=placeholder, font=FONTS["body"], height=42,
                             corner_radius=8, border_color=theme.BORDER, fg_color=theme.CARD,
                             text_color=theme.TEXT)
        entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        entry.bind("<Return>", lambda _e: rebuild())
        self.searches[tab] = entry

        def clear() -> None:
            entry.delete(0, "end")
            rebuild()

        ctk.CTkButton(bar, text="Search", width=100, height=42, font=FONTS["button"],
                      fg_color=theme.ACCENT, hover_color=theme.ACCENT_HOVER, corner_radius=21,
                      command=rebuild).grid(row=0, column=1)
        ctk.CTkButton(bar, text="Clear", width=80, height=42, font=FONTS["button"],
                      fg_color="transparent", hover_color=theme.ACCENT_SOFT,
                      text_color=theme.ACCENT, border_width=2, border_color=theme.ACCENT,
                      corner_radius=21, command=clear).grid(row=0, column=2, padx=(8, 0))

    def _query(self, tab) -> str:
        entry = self.searches.get(tab)
        return entry.get().strip().lower() if entry else ""

    @staticmethod
    def _match(query: str, *fields) -> bool:
        """True if the query is empty or appears in any field (case-insensitive)."""
        return not query or any(query in str(f).lower() for f in fields if f)

    # ---------------------------------------------------------------------
    def on_show(self) -> None:
        self.refresh()

    def _logout(self) -> None:
        self.app.admin_logged_in = False
        self.app.show("home")

    def refresh(self) -> None:
        self._build_stats()
        self._build_prayers()
        self._build_assistance()
        self._build_followups()
        self._build_posts()

    # ---- helpers --------------------------------------------------------
    def _clear(self, tab) -> ctk.CTkScrollableFrame:
        sf = self.lists[tab]
        for child in sf.winfo_children():
            child.destroy()
        return sf

    def _empty(self, sf, text: str) -> None:
        ctk.CTkLabel(sf, text=text, font=FONTS["body"], text_color=theme.MUTED
                     ).grid(row=0, column=0, pady=30)

    def _card(self, sf, row: int) -> ctk.CTkFrame:
        card = ctk.CTkFrame(sf, fg_color=theme.CARD, corner_radius=10, border_width=1,
                            border_color=theme.SOFT_BORDER)
        card.grid(row=row, column=0, sticky="ew", padx=6, pady=6)
        card.columnconfigure(0, weight=1)
        return card

    def _build_stats(self) -> None:
        for child in self.stats.winfo_children():
            child.destroy()
        new_prayers = sum(1 for p in store.PRAYERS if p["status"] == "New")
        open_assist = sum(1 for a in store.ASSISTANCE if a["status"] != "Resolved")
        urgent = sum(1 for a in store.ASSISTANCE
                     if a["urgency"] == "Urgent" and a["status"] != "Resolved")
        new_follow = sum(1 for f in store.FOLLOWUPS if f["status"] == "New")
        items = [("New prayers", new_prayers, theme.INFO),
                 ("Open requests", open_assist, theme.WARN),
                 ("Urgent", urgent, theme.DANGER),
                 ("New follow-ups", new_follow, theme.INFO),
                 ("Posts", len(store.POSTS), theme.ACCENT)]
        for i, (label, value, color) in enumerate(items):
            chip = ctk.CTkFrame(self.stats, fg_color=theme.CARD, corner_radius=10, border_width=1,
                                border_color=theme.SOFT_BORDER)
            chip.grid(row=0, column=i, padx=(0, 10), pady=4)
            ctk.CTkLabel(chip, text=str(value), font=FONTS["h1"], text_color=color
                         ).pack(side="left", padx=(14, 6), pady=8)
            ctk.CTkLabel(chip, text=label, font=FONTS["small"], text_color=theme.MUTED
                         ).pack(side="left", padx=(0, 14))

    # ---- tabs -----------------------------------------------------------
    def _build_prayers(self) -> None:
        sf = self._clear(self.t_prayers)
        q = self._query(self.t_prayers)
        if not store.PRAYERS:
            return self._empty(sf, "No prayer requests yet.")
        rows = [p for p in store.PRAYERS
                if self._match(q, p["code"], p["category"], p["for"], p["text"], p["contact"],
                               p["status"], "public" if p["public"] else "private")]
        if not rows:
            return self._empty(sf, f"No prayer requests match \"{q}\".")
        for i, p in enumerate(sorted(rows, key=lambda r: -r["time"].timestamp())):
            card = self._card(sf, i)
            head = ctk.CTkFrame(card, fg_color="transparent")
            head.grid(row=0, column=0, sticky="ew", padx=14, pady=(10, 0))
            ctk.CTkLabel(head, text=p["code"], font=FONTS["h3"], text_color=theme.ACCENT
                         ).pack(side="left")
            badge(head, p["status"], STATUS_COLORS[p["status"]]).pack(side="left", padx=8)
            badge(head, "Public" if p["public"] else "Private",
                  theme.ACCENT if p["public"] else "#7A7A7A").pack(side="left")
            ctk.CTkLabel(head, text=p["time"].strftime("%b %d, %I:%M %p"), font=FONTS["small"],
                         text_color=theme.MUTED).pack(side="right")
            meta = f"For: {p['for']}   ·   Topic: {p['category']}"
            meta += f"   ·   Contact: {p['contact']}" if p["contact"] else "   ·   No contact given"
            ctk.CTkLabel(card, text=meta,
                         font=FONTS["small"], text_color=theme.MUTED, anchor="w"
                         ).grid(row=1, column=0, sticky="w", padx=14, pady=(2, 0))
            ctk.CTkLabel(card, text=p["text"], font=FONTS["body"], text_color=theme.TEXT,
                         anchor="w", justify="left", wraplength=780
                         ).grid(row=2, column=0, sticky="w", padx=14, pady=(6, 4))
            self._status_menu(card, 3, store.PRAYERS, p, store.PRAYER_STATUSES)

    def _build_assistance(self) -> None:
        sf = self._clear(self.t_assist)
        q = self._query(self.t_assist)
        if not store.ASSISTANCE:
            return self._empty(sf, "No assistance requests yet.")
        rows = [a for a in store.assistance_sorted()
                if self._match(q, a["code"], a["kind"], a["urgency"], a["status"], a["details"],
                               a["pickup"], (a["extra"] or {}).get("name"),
                               (a["extra"] or {}).get("contact"))]
        if not rows:
            return self._empty(sf, f"No assistance requests match \"{q}\".")
        for i, a in enumerate(rows):
            card = self._card(sf, i)
            head = ctk.CTkFrame(card, fg_color="transparent")
            head.grid(row=0, column=0, sticky="ew", padx=14, pady=(10, 0))
            ctk.CTkLabel(head, text=a["code"], font=FONTS["h3"], text_color=theme.ACCENT
                         ).pack(side="left")
            badge(head, a["urgency"], URGENCY_COLORS.get(a["urgency"], "#7A7A7A")
                  ).pack(side="left", padx=(8, 0))
            badge(head, a["status"], STATUS_COLORS[a["status"]]).pack(side="left", padx=6)
            ctk.CTkLabel(head, text=a["time"].strftime("%b %d, %I:%M %p"), font=FONTS["small"],
                         text_color=theme.MUTED).pack(side="right")
            ctk.CTkLabel(card, text=f"{a['kind']}   ·   {a['people']}   ·   {a['pickup']}",
                         font=FONTS["small"], text_color=theme.MUTED, anchor="w", justify="left",
                         wraplength=780).grid(row=1, column=0, sticky="w", padx=14, pady=(2, 0))
            ctk.CTkLabel(card, text=a["details"], font=FONTS["body"], text_color=theme.TEXT,
                         anchor="w", justify="left", wraplength=780
                         ).grid(row=2, column=0, sticky="w", padx=14, pady=(6, 4))
            self._details_box(card, 3, a)
            self._status_menu(card, 4, store.ASSISTANCE, a, store.ASSIST_STATUSES)

    def _details_box(self, card, row, a) -> None:
        """Extra details the requester sent after their request was accepted."""
        extra = a["extra"]
        if not extra and a["status"] not in ("Accepted", "In progress"):
            return
        box = ctk.CTkFrame(card, fg_color=theme.ACCENT_SOFT if extra else theme.NOTICE_BG,
                           corner_radius=8)
        box.grid(row=row, column=0, sticky="ew", padx=14, pady=(2, 8))
        if extra:
            lines = [f"Name: {extra['name']}   ·   Contact: {extra['contact']}"]
            if extra["when"]:
                lines.append(f"Best time: {extra['when']}")
            if extra["notes"]:
                lines.append(f"Notes: {extra['notes']}")
            title, body = "Details from requester", "\n".join(lines)
        else:
            title, body = "Waiting for details", ("Accepted. The requester has not sent their "
                                                  "name and contact number yet.")
        ctk.CTkLabel(box, text=title, font=FONTS["small"], text_color=theme.ACCENT, anchor="w"
                     ).pack(fill="x", padx=12, pady=(8, 0))
        ctk.CTkLabel(box, text=body, font=FONTS["small"], text_color=theme.TEXT, anchor="w",
                     justify="left", wraplength=760).pack(fill="x", padx=12, pady=(0, 8))

    def _build_followups(self) -> None:
        sf = self._clear(self.t_follow)
        query = self._query(self.t_follow)
        matches = [f for f in store.FOLLOWUPS
                   if self._match(query, f["ref"], f["message"], f["contact"])]
        if not store.FOLLOWUPS:
            return self._empty(sf, "No follow-up messages yet.")
        if not matches:
            return self._empty(sf, f"No follow-ups match \"{query}\".")
        ordered = sorted(matches,
                         key=lambda f: (f["status"] == "Done", -f["time"].timestamp()))
        for i, f in enumerate(ordered):
            card = self._card(sf, i)
            head = ctk.CTkFrame(card, fg_color="transparent")
            head.grid(row=0, column=0, sticky="ew", padx=14, pady=(10, 0))
            ctk.CTkLabel(head, text=f["ref"], font=FONTS["h3"], text_color=theme.ACCENT
                         ).pack(side="left")
            badge(head, f["status"], STATUS_COLORS[f["status"]]).pack(side="left", padx=8)
            ctk.CTkLabel(head, text=f["time"].strftime("%b %d, %I:%M %p"), font=FONTS["small"],
                         text_color=theme.MUTED).pack(side="right")
            kind = "Prayer" if f["kind"] == "prayer" else "Assistance"
            contact = f["contact"] or "none given"
            ctk.CTkLabel(card, text=f"{kind} request   ·   Contact: {contact}",
                         font=FONTS["small"], text_color=theme.MUTED, anchor="w"
                         ).grid(row=1, column=0, sticky="w", padx=14, pady=(2, 0))
            ctk.CTkLabel(card, text=f["message"], font=FONTS["body"], text_color=theme.TEXT,
                         anchor="w", justify="left", wraplength=780
                         ).grid(row=2, column=0, sticky="w", padx=14, pady=(6, 4))
            self._status_menu(card, 3, store.FOLLOWUPS, f, store.FOLLOWUP_STATUSES)

    def _build_posts(self) -> None:
        sf = self._clear(self.t_posts)
        if not store.POSTS:
            return self._empty(sf, "No community posts yet.")
        for i, post in enumerate(list(store.POSTS)):
            card = self._card(sf, i)
            head = ctk.CTkFrame(card, fg_color="transparent")
            head.grid(row=0, column=0, sticky="ew", padx=14, pady=(10, 0))
            ctk.CTkLabel(head, text="Anonymous", font=FONTS["h3"], text_color=theme.TEXT).pack(side="left")
            ctk.CTkLabel(head, text=post["time"].strftime("%b %d, %I:%M %p"), font=FONTS["small"],
                         text_color=theme.MUTED).pack(side="right")
            text = (post["title"] + "\n" if post["title"] else "") + post["body"]
            ctk.CTkLabel(card, text=text, font=FONTS["body"], text_color=theme.TEXT, anchor="w",
                         justify="left", wraplength=780).grid(row=1, column=0, sticky="w",
                                                             padx=14, pady=(6, 4))
            ctk.CTkButton(card, text="Remove post", width=110, height=30, font=FONTS["small"],
                          fg_color=theme.DANGER, hover_color=theme.DANGER_HOVER,
                          command=lambda p=post: self._delete(p)
                          ).grid(row=2, column=0, sticky="w", padx=14, pady=(2, 12))

    def _status_menu(self, card, row, records, rec, statuses) -> None:
        line = ctk.CTkFrame(card, fg_color="transparent")
        line.grid(row=row, column=0, sticky="w", padx=14, pady=(0, 12))
        ctk.CTkLabel(line, text="Status", font=FONTS["small"], text_color=theme.MUTED
                     ).pack(side="left", padx=(0, 8))
        menu = ctk.CTkOptionMenu(
            line, values=statuses, width=140, height=30, font=FONTS["small"],
            fg_color=theme.CARD, text_color=theme.TEXT, button_color=theme.ACCENT,
            button_hover_color=theme.ACCENT_HOVER, dropdown_fg_color=theme.CARD,
            dropdown_text_color=theme.TEXT, dropdown_hover_color=theme.ACCENT_SOFT,
            command=lambda value, c=rec["code"]: self._set_status(records, c, value))
        menu.set(rec["status"])
        menu.pack(side="left")

    def _set_status(self, records, code: str, value: str) -> None:
        store.set_status(records, code, value)
        self.after(20, self.refresh)  # defer: the clicked widget gets rebuilt

    def _delete(self, post: dict) -> None:
        store.delete_post(post)
        self.after(20, self.refresh)