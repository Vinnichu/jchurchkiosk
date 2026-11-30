"""Assistance request form (anonymous)."""
import customtkinter as ctk

import store
import theme
from ui import (CharCounter, SuccessView, consent_block, counter_label, error_label,
                field_label, form_card, ghost_button, notice, page_heading, primary_button,
                styled_menu, styled_segmented, styled_textbox)

KINDS = ["Food / groceries", "Medical / medicine", "Financial support", "School needs",
         "Shelter / housing", "Counseling / someone to talk to", "Other"]
URGENCY = ["Can wait", "Soon", "Urgent"]
PEOPLE = ["Just me", "2 people", "3-5 people", "6 or more"]
PICKUP = ["Pick up at the kiosk desk", "Visit the church office",
          "A volunteer meets me at the kiosk"]


class AssistancePage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=theme.PANEL, corner_radius=14, border_width=1,
                         border_color=theme.BORDER)
        self.app = app

        self.scroll = ctk.CTkScrollableFrame(self, fg_color=theme.PANEL, corner_radius=0)
        self.scroll.pack(fill="both", expand=True, padx=4, pady=4)
        page_heading(self.scroll, "Request Assistance",
                     "Tell us what kind of help you need. No name or contact details are "
                     "needed. You will get a reference code to claim your help in person.")

        form = form_card(self.scroll)
        notice(form, "No name or contact details are needed now. If your request is accepted, "
                     "we will ask for a few details through Contact Us using your reference "
                     "code. In a life-threatening emergency, call 911 right away.")

        field_label(form, "What kind of help do you need?")
        self.kind = styled_menu(form, KINDS)

        field_label(form, "How urgent is it?")
        self.urgency = styled_segmented(form, URGENCY, "Soon")

        field_label(form, "How many people need help?")
        self.people = styled_menu(form, PEOPLE)

        field_label(form, "Tell us more", "Keep it general, for example: \"groceries for one week\".")
        self.text = styled_textbox(form, 130)
        self.counter_lbl = counter_label(form)
        self.counter = CharCounter(self.text, self.counter_lbl, store.MAX_ASSIST)

        field_label(form, "How would you like to receive help?")
        self.pickup = styled_menu(form, PICKUP)

        self.consent = consent_block(form, app)
        self.error = error_label(form)

        row = ctk.CTkFrame(form, fg_color="transparent")
        row.pack(fill="x", padx=theme.CARD_X, pady=(14, 28))
        primary_button(row, "Send request", self._submit, 200).pack(side="left")
        ghost_button(row, "Clear form", self._clear, 130).pack(side="left", padx=12)

        self.success = SuccessView(
            self, "Request sent",
            "Your request was sent anonymously. Once it is accepted, use your reference "
            "code on the Contact Us page to send the details we need to arrange your help.",
            on_again=self.show_form, again_text="Send another", on_home=lambda: app.show("home"),
            on_contact=lambda: app.show("contact"))

    # ---------------------------------------------------------------------
    def on_show(self) -> None:
        self.show_form()

    def show_form(self) -> None:
        self.success.pack_forget()
        self.scroll.pack(fill="both", expand=True, padx=4, pady=4)

    def _clear(self) -> None:
        self.text.delete("1.0", "end")
        self.consent.deselect()
        self.kind.set(KINDS[0])
        self.urgency.set("Soon")
        self.people.set(PEOPLE[0])
        self.pickup.set(PICKUP[0])
        self.counter.update()
        self.error.configure(text="")

    def _submit(self) -> None:
        text = self.text.get("1.0", "end").strip()
        if len(text) < 10:
            return self._err("Please tell us a little more (at least 10 characters).")
        if len(text) > store.MAX_ASSIST:
            return self._err(f"Your message is too long. Please keep it under "
                             f"{store.MAX_ASSIST} characters.")
        pii = store.find_pii(text)
        if pii:
            return self._err(f"Your message seems to include {pii}. Please remove it. You can share "
                             "contact details later through Contact Us.")
        if not self.consent.get():
            return self._err("Please tick the box to confirm you agree to the Data Privacy Notice.")

        code = store.add_assistance(self.kind.get(), self.urgency.get(), self.people.get(),
                                    text, self.pickup.get())
        self._clear()
        self.success.set_code(code)
        self.scroll.pack_forget()
        self.success.pack(fill="both", expand=True)

    def _err(self, msg: str) -> None:
        self.error.configure(text=msg)
