"""Contact Us: follow up on a request using its reference code.

- Look up a request by reference code (shows its status only, never the content).
- Assistance requests that were accepted ask for extra details (name, contact number...).
- Anyone can send a follow-up message to the church team.
"""
import customtkinter as ctk

import store
import theme
from theme import FONTS
from ui import (CharCounter, counter_label, field_label, form_card, ghost_button, page_heading,
                primary_button, styled_entry, styled_textbox)

KIND_LABEL = {"prayer": "Prayer request", "assistance": "Assistance request"}
STATUS_COLOR = {"New": theme.INFO, "Prayed": theme.SUCCESS, "Accepted": theme.SUCCESS,
                "In progress": theme.WARN, "Resolved": theme.SUCCESS}
MAX_FOLLOWUP = 400


class ContactPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=theme.PANEL, corner_radius=14, border_width=1,
                         border_color=theme.BORDER)
        self.app = app
        self.scroll = ctk.CTkScrollableFrame(self, fg_color=theme.PANEL, corner_radius=0)
        self.scroll.pack(fill="both", expand=True, padx=4, pady=4)
        page_heading(self.scroll, "Contact Us",
                     "Want a follow-up on your request? Enter the reference code you received "
                     "when you sent it.")

        # ---- Step 1: find the request -------------------------------------
        lookup = form_card(self.scroll)
        field_label(lookup, "Your reference code", "For example PRY-7K2MQ or AST-9XH4D")
        self.code_entry = styled_entry(lookup, "Enter your code")
        self.code_entry.bind("<Return>", lambda _e: self._find())
        self.lookup_error = ctk.CTkLabel(lookup, text="", font=FONTS["small"],
                                         text_color=theme.DANGER, anchor="w")
        self.lookup_error.pack(fill="x", padx=theme.CARD_X, pady=(8, 0))
        row = ctk.CTkFrame(lookup, fg_color="transparent")
        row.pack(fill="x", padx=theme.CARD_X, pady=(8, 28))
        primary_button(row, "Find my request", self._find, 200).pack(side="left")

        # ---- Step 2: filled in after a successful lookup --------------------
        self.result = ctk.CTkFrame(self.scroll, fg_color="transparent")
        self.result.pack(fill="x")

    # ---------------------------------------------------------------------
    def on_show(self) -> None:
        self.code_entry.delete(0, "end")
        self.lookup_error.configure(text="")
        self._clear_result()
        try:
            self.scroll._parent_canvas.yview_moveto(0)
        except Exception:
            pass

    def _clear_result(self) -> None:
        for child in self.result.winfo_children():
            child.destroy()

    def _find(self) -> None:
        code = self.code_entry.get().strip()
        self._clear_result()
        if not code:
            return self.lookup_error.configure(text="Please enter your reference code.")
        found = store.find_by_code(code)
        if not found:
            return self.lookup_error.configure(
                text="We could not find that code. Please check it and try again.")
        self.lookup_error.configure(text="")
        kind, rec = found
        self._show_status(kind, rec)
        if kind == "assistance" and rec["status"] in ("Accepted", "In progress"):
            self._show_details_form(rec)
        self._show_followup_form(kind, rec)

    # ---- status card ------------------------------------------------------
    def _show_status(self, kind: str, rec: dict) -> None:
        card = form_card(self.result)
        head = ctk.CTkFrame(card, fg_color="transparent")
        head.pack(fill="x", padx=theme.CARD_X, pady=(24, 0))
        ctk.CTkLabel(head, text=rec["code"], font=FONTS["h2"], text_color=theme.ACCENT
                     ).pack(side="left")
        ctk.CTkLabel(head, text=f"  {rec['status']}  ", font=FONTS["small"],
                     text_color="#FFFFFF", fg_color=STATUS_COLOR.get(rec["status"], theme.MUTED),
                     corner_radius=12, height=26).pack(side="left", padx=12)
        ctk.CTkLabel(card, text=f"{KIND_LABEL[kind]}  ·  sent "
                                f"{rec['time'].strftime('%b %d, %I:%M %p')}",
                     font=FONTS["small"], text_color=theme.MUTED, anchor="w"
                     ).pack(fill="x", padx=theme.CARD_X, pady=(4, 0))
        help_text = (store.PRAYER_HELP if kind == "prayer" else store.ASSIST_HELP)[rec["status"]]
        ctk.CTkLabel(card, text=help_text, font=FONTS["body"], text_color=theme.TEXT,
                     anchor="w", justify="left", wraplength=780
                     ).pack(fill="x", padx=theme.CARD_X, pady=(12, 24))

    # ---- extra details for accepted assistance ----------------------------
    def _show_details_form(self, rec: dict) -> None:
        extra = rec["extra"]
        card = form_card(self.result)
        ctk.CTkLabel(card, text="Details we need to arrange your help", font=FONTS["h2"],
                     text_color=theme.TEXT, anchor="w"
                     ).pack(fill="x", padx=theme.CARD_X, pady=(24, 0))
        ctk.CTkLabel(card, text="Only our authorized volunteers can see this. It is used only "
                                "to deliver your help.",
                     font=FONTS["small"], text_color=theme.MUTED, anchor="w"
                     ).pack(fill="x", padx=theme.CARD_X)
        if extra:
            ctk.CTkLabel(card, text="✓ Details received. You can update them below if anything "
                                    "changes.", font=FONTS["small"], text_color=theme.SUCCESS,
                         anchor="w").pack(fill="x", padx=theme.CARD_X, pady=(10, 0))

        field_label(card, "Full name")
        name = styled_entry(card, "Name we should call you")
        field_label(card, "Contact number")
        contact = styled_entry(card, "e.g. 0917 123 4567")
        field_label(card, "Best day or time to claim your help (optional)")
        when = styled_entry(card, "e.g. Saturday morning")
        field_label(card, "Anything else we should know? (optional)")
        notes = styled_textbox(card, 90)

        if extra:
            name.insert(0, extra["name"])
            contact.insert(0, extra["contact"])
            when.insert(0, extra["when"])
            notes.insert("1.0", extra["notes"])

        err = ctk.CTkLabel(card, text="", font=FONTS["small"], text_color=theme.DANGER,
                           anchor="w", justify="left", wraplength=780)
        err.pack(fill="x", padx=theme.CARD_X, pady=(10, 0))

        def submit() -> None:
            if not name.get().strip():
                return err.configure(text="Please enter your name.", text_color=theme.DANGER)
            if not store.valid_contact(contact.get()):
                return err.configure(text="Please enter a valid contact number.",
                                     text_color=theme.DANGER)
            store.save_assist_details(rec, name.get(), contact.get(), when.get(),
                                      notes.get("1.0", "end"))
            err.configure(text="Thank you! Your details were sent to our team.",
                          text_color=theme.SUCCESS)

        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(fill="x", padx=theme.CARD_X, pady=(10, 28))
        primary_button(row, "Update details" if extra else "Send details", submit, 200
                       ).pack(side="left")

    # ---- follow-up message --------------------------------------------------
    def _show_followup_form(self, kind: str, rec: dict) -> None:
        card = form_card(self.result)
        ctk.CTkLabel(card, text="Send a message to our team", font=FONTS["h2"],
                     text_color=theme.TEXT, anchor="w"
                     ).pack(fill="x", padx=theme.CARD_X, pady=(24, 0))
        ctk.CTkLabel(card, text="Have a question or want someone to follow up with you?",
                     font=FONTS["small"], text_color=theme.MUTED, anchor="w"
                     ).pack(fill="x", padx=theme.CARD_X)

        field_label(card, "Your message")
        msg = styled_textbox(card, 100)
        counter_lbl = counter_label(card)
        counter = CharCounter(msg, counter_lbl, MAX_FOLLOWUP)
        field_label(card, "Contact number (optional)",
                    "Add this if you would like us to call or text you back.")
        contact = styled_entry(card, "e.g. 0917 123 4567")

        err = ctk.CTkLabel(card, text="", font=FONTS["small"], text_color=theme.DANGER,
                           anchor="w", justify="left", wraplength=780)
        err.pack(fill="x", padx=theme.CARD_X, pady=(10, 0))

        def submit() -> None:
            text = msg.get("1.0", "end").strip()
            number = contact.get().strip()
            if len(text) < 5:
                return err.configure(text="Please write a short message.", text_color=theme.DANGER)
            if len(text) > MAX_FOLLOWUP:
                return err.configure(text=f"Your message is too long. Please keep it under "
                                          f"{MAX_FOLLOWUP} characters.", text_color=theme.DANGER)
            if store.find_pii(text):
                return err.configure(text="Please put your phone number in the contact field "
                                          "instead of the message.", text_color=theme.DANGER)
            if number and not store.valid_contact(number):
                return err.configure(text="That contact number does not look right. "
                                          "Please check it, or leave it blank.",
                                     text_color=theme.DANGER)
            store.add_followup(rec["code"], kind, text, number)
            msg.delete("1.0", "end")
            contact.delete(0, "end")
            counter.update()
            err.configure(text="Message sent. Our team will get back to you.",
                          text_color=theme.SUCCESS)

        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(fill="x", padx=theme.CARD_X, pady=(10, 28))
        primary_button(row, "Send message", submit, 200).pack(side="left")
        ghost_button(row, "Back to Home", lambda: self.app.show("home"), 160
                     ).pack(side="left", padx=12)
