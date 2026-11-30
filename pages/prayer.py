"""Prayer request form (anonymous)."""
import customtkinter as ctk

import store
import theme
from theme import FONTS
from ui import (CharCounter, SuccessView, consent_block, counter_label, error_label,
                field_label, form_card, ghost_button, notice, page_heading, primary_button,
                styled_entry, styled_menu, styled_segmented, styled_textbox)

CATEGORIES = ["Healing & health", "Family & relationships", "Guidance & decisions",
              "Thanksgiving", "Grief & comfort", "Work & finances", "Other"]
FOR_WHOM = ["Myself", "Family", "Friend", "Community"]
VISIBILITY = ["Private", "Public"]


class PrayerPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=theme.PANEL, corner_radius=14, border_width=1,
                         border_color=theme.BORDER)
        self.app = app

        self.scroll = ctk.CTkScrollableFrame(self, fg_color=theme.PANEL, corner_radius=0)
        self.scroll.pack(fill="both", expand=True, padx=4, pady=4)
        page_heading(self.scroll, "Prayer Request",
                     "Share what is on your heart. You do not need to give your name. "
                     "Our prayer team will pray for you anonymously.")

        form = form_card(self.scroll)
        notice(form, "You can stay anonymous. Please do not put names, phone numbers or "
                     "addresses in your request. If you want us to reach you, use the optional "
                     "contact field below.")

        field_label(form, "Who is this prayer for?")
        self.for_whom = styled_segmented(form, FOR_WHOM, FOR_WHOM[0])

        field_label(form, "Topic")
        self.category = styled_menu(form, CATEGORIES)

        field_label(form, "Your prayer request", "Write as much or as little as you like.")
        self.text = styled_textbox(form, 150)
        self.counter_lbl = counter_label(form)
        self.counter = CharCounter(self.text, self.counter_lbl, store.MAX_PRAYER)

        field_label(form, "Who can see this request?",
                    "Private: only our prayer team. Public: also shown anonymously on the "
                    "community feed.")
        self.visibility = styled_segmented(form, VISIBILITY, VISIBILITY[0])

        field_label(form, "Contact number (optional)",
                    "Only if you would like our prayer team to reach out. It stays private "
                    "and is never shown on the feed.")
        self.contact = styled_entry(form, "e.g. 0917 123 4567")

        self.consent = consent_block(form, app)
        self.error = error_label(form)

        row = ctk.CTkFrame(form, fg_color="transparent")
        row.pack(fill="x", padx=theme.CARD_X, pady=(14, 28))
        primary_button(row, "Send prayer request", self._submit, 220).pack(side="left")
        ghost_button(row, "Clear form", self._clear, 130).pack(side="left", padx=12)

        self.success = SuccessView(
            self, "Prayer request sent",
            "Thank you for trusting us with this. Our team will pray for you.",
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
        self.visibility.set(VISIBILITY[0])
        self.contact.delete(0, "end")
        self.for_whom.set(FOR_WHOM[0])
        self.category.set(CATEGORIES[0])
        self.counter.update()
        self.error.configure(text="")

    def _submit(self) -> None:
        text = self.text.get("1.0", "end").strip()
        if len(text) < 10:
            return self._err("Please write a little more (at least 10 characters).")
        if len(text) > store.MAX_PRAYER:
            return self._err(f"Your request is too long. Please keep it under "
                             f"{store.MAX_PRAYER} characters.")
        pii = store.find_pii(text)
        if pii:
            return self._err(f"Your request seems to include {pii}. Please remove it and use the "
                             "contact field instead.")
        contact = self.contact.get().strip()
        if contact and not store.valid_contact(contact):
            return self._err("That contact number does not look right. "
                             "Please check it, or leave it blank.")
        if not self.consent.get():
            return self._err("Please tick the box to confirm you agree to the Data Privacy Notice.")

        code = store.add_prayer(self.for_whom.get(), self.category.get(), text,
                                self.visibility.get() == "Public", contact)
        self._clear()
        self.success.set_code(code)
        self.scroll.pack_forget()
        self.success.pack(fill="both", expand=True)

    def _err(self, msg: str) -> None:
        self.error.configure(text=msg)
