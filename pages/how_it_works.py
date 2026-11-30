"""How it works + Data Privacy Notice (RA 10173, Data Privacy Act of 2012)."""
import customtkinter as ctk

import theme
from theme import FONTS
from ui import ghost_button, page_heading, primary_button

STEPS = [
    ("Choose what you need",
     "Post a blessing on the Home feed, send a Prayer request, or ask for Assistance. "
     "Everything is done right here at the kiosk."),
    ("Stay anonymous",
     "There is no account and no name field. Please do not type personal details. "
     "The kiosk will warn you if your text looks like a phone number, email or link."),
    ("Save your reference code",
     "Prayer and assistance requests give you a short code (for example AST-7K2MQ). "
     "It works like a receipt and is the only link between you and your request, so keep it private."),
    ("Follow up with Contact Us",
     "Enter your code on the Contact Us page to check your status or send our team a message. "
     "If your assistance request is accepted, you will be asked for your name and contact "
     "number there so a volunteer can arrange your help."),
]

PRIVACY = [
    ("What we collect",
     "What you type and choose: your post, prayer or assistance details, options such as "
     "topic and urgency, and the time you sent it. Contact details are optional and are "
     "collected only if you choose to give them: a contact number with a prayer request or "
     "follow-up message, or your name and contact number after an assistance request is "
     "accepted. We do not collect your email, address, location, photos or device information."),
    ("Why we collect it",
     "To show public posts on the community feed, to pray for your request, to arrange "
     "help, and to follow up when you ask us to. Private prayer requests and all contact "
     "details are seen only by authorized volunteers, and are never shown on the feed. We "
     "do not use your information for anything else, and we never sell or share it."),
    ("Our principles",
     "Transparency: we tell you plainly what happens to your information. "
     "Legitimate purpose: we use it only for the church's stated ministries. "
     "Proportionality: we ask only for what we need."),
    ("Sensitive information",
     "Health, family, financial and religious details can be sensitive under the Act. "
     "Share only what you are comfortable with, and avoid naming yourself or other people."),
    ("How long we keep it",
     "In this prototype, everything is kept only in the kiosk's memory and is erased when "
     "the app closes. Nothing is saved to a file or sent over a network."),
    ("Your rights",
     "The Data Privacy Act gives you the right to be informed, to object, to access, to "
     "correct, to erase or block, to data portability, to claim damages, and to complain to "
     "the National Privacy Commission (privacy.gov.ph). Because this kiosk holds no "
     "identifying details unless you give them, we can act on these rights only when you "
     "give your reference code."),
    ("Consent",
     "By ticking the consent box and sending a form, you agree to this notice. Posting on "
     "the feed is also voluntary, and you may choose not to submit anything."),
    ("Questions or concerns",
     "Data Protection Officer: [name of church DPO]   |   Email: [dpo@jchurch.example]\n"
     "(Placeholders for the demo.)"),
]


class HowItWorksPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=theme.PANEL, corner_radius=14, border_width=1,
                         border_color=theme.BORDER)
        self.app = app
        self.scroll = ctk.CTkScrollableFrame(self, fg_color=theme.PANEL, corner_radius=0)
        self.scroll.pack(fill="both", expand=True, padx=4, pady=4)

        page_heading(self.scroll, "How it works",
                     "Four simple steps. No account, no name needed.")

        # ---- Steps ---------------------------------------------------------
        for i, (title, desc) in enumerate(STEPS, start=1):
            card = ctk.CTkFrame(self.scroll, fg_color=theme.CARD, corner_radius=12,
                                border_width=1, border_color=theme.SOFT_BORDER)
            card.pack(fill="x", padx=theme.PAGE_X, pady=7)
            card.columnconfigure(1, weight=1)
            ctk.CTkLabel(card, text=str(i), width=44, height=44, corner_radius=22,
                         fg_color=theme.ACCENT, text_color="#FFFFFF", font=FONTS["h2"]
                         ).grid(row=0, column=0, rowspan=2, padx=18, pady=16)
            ctk.CTkLabel(card, text=title, font=FONTS["h3"], text_color=theme.TEXT, anchor="w"
                         ).grid(row=0, column=1, sticky="w", pady=(12, 0))
            ctk.CTkLabel(card, text=desc, font=FONTS["body"], text_color=theme.MUTED, anchor="w",
                         justify="left", wraplength=760).grid(row=1, column=1, sticky="w",
                                                             padx=(0, 16), pady=(2, 12))

        # ---- Data privacy --------------------------------------------------
        ctk.CTkLabel(self.scroll, text="Data Privacy Notice", font=FONTS["h1"],
                     text_color=theme.TEXT, anchor="w").pack(fill="x", padx=theme.PAGE_X, pady=(32, 2))
        ctk.CTkLabel(self.scroll,
                     text="Based on Republic Act No. 10173, the Data Privacy Act of 2012 "
                          "(Philippines).", font=FONTS["body"], text_color=theme.MUTED,
                     anchor="w").pack(fill="x", padx=theme.PAGE_X, pady=(0, 6))

        for title, body in PRIVACY:
            card = ctk.CTkFrame(self.scroll, fg_color=theme.CARD, corner_radius=12,
                                border_width=1, border_color=theme.SOFT_BORDER)
            card.pack(fill="x", padx=theme.PAGE_X, pady=7)
            ctk.CTkLabel(card, text=title, font=FONTS["h3"], text_color=theme.ACCENT, anchor="w"
                         ).pack(fill="x", padx=22, pady=(14, 0))
            ctk.CTkLabel(card, text=body, font=FONTS["body"], text_color=theme.TEXT, anchor="w",
                         justify="left", wraplength=800).pack(fill="x", padx=22, pady=(4, 16))

        ctk.CTkLabel(self.scroll,
                     text="Prototype notice: this is sample wording for a demo. Please have your Data "
                          "Protection Officer or legal counsel review it before real use.", font=FONTS["small"], text_color=theme.MUTED,
                     anchor="w", justify="left", wraplength=820).pack(fill="x", padx=theme.PAGE_X, pady=(8, 4))

        row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        row.pack(fill="x", padx=theme.PAGE_X, pady=(8, 30))
        primary_button(row, "Back to Home", lambda: app.show("home"), 170).pack(side="left")
        ghost_button(row, "Send a prayer request", lambda: app.show("prayer"), 220).pack(side="left", padx=12)

    def on_show(self) -> None:
        try:
            self.scroll._parent_canvas.yview_moveto(0)
        except Exception:
            pass
