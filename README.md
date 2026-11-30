<<<<<<< HEAD
# J Church Community Kiosk (Frontend Prototype)

Frontend-only hackathon prototype built with **Python + CustomTkinter**.
No backend, no database, anonymous only. Everything lives in memory and is
erased when the app closes.

## Run it (VS Code)

1. Unzip and open the `j_church_kiosk` folder in VS Code (File > Open Folder).
2. Open a terminal (Ctrl+`) and create a virtual environment:
   ```
   python -m venv .venv
   .venv\Scripts\activate          # Windows
   source .venv/bin/activate       # macOS / Linux
   pip install -r requirements.txt
   ```
3. Run `python main.py`, or press F5 ("Run J Church Kiosk").

Linux only: if you get `No module named tkinter`, run `sudo apt install python3-tk`.

Keys: **F11** = fullscreen kiosk mode, **Esc** = exit fullscreen.

## Pages

| Page | File | What it does |
|------|------|--------------|
| Home | `pages/landing.py` | Anonymous posting area + community feed (hashtags highlighted) |
| Prayer | `pages/prayer.py` | Prayer request form: private/public choice, optional contact number, gives a reference code |
| Assistance | `pages/assistance.py` | Anonymous assistance form, gives a reference code |
| Contact Us | `pages/contact.py` | Look up a request by reference code, send extra details (accepted assistance), message the team |
| How it works | `pages/how_it_works.py` | 4 steps + Data Privacy Notice (RA 10173) |
| Admin login | `pages/admin_login.py` | Hidden login (see below) |
| Admin dashboard | `pages/admin_dashboard.py` | View/manage prayers, assistance, posts |

## Hidden admin access (demo)

A desktop app has no URLs, so the admin login is hidden instead of listed in the nav:

- Press **Ctrl + Shift + A**, or
- **Tap the church logo 5 times** within 3 seconds (works on touchscreens).

Demo credentials: `admin` / `demo123` (hardcoded in `store.py` - NOT real security).
The dashboard shows prayer requests, assistance requests (urgent first, with reference
codes) and feed posts. Admins can change request status, see contact details and follow-up messages, and delete posts. Assistance status flow: New > Accepted > In progress > Resolved. Once accepted, the requester sends their name and contact number on the Contact Us page; the admin sees them on the request card. Sample
requests are pre-loaded so the dashboard isn't empty (`store.seed_admin_demo()`).

## Project layout

```
main.py        app window, header nav, background image
store.py       in-memory fake backend + PII guard (swap for an API later)
theme.py       colors and fonts
ui.py          shared widgets (avatar, logo, buttons, success screen)
pages/         the four screens
assets/        bgchurch.jpg
```

## Demo notes

- Posts, prayers and assistance requests are stored in Python lists in `store.py`.
- Forms block text that looks like an email, phone number or link (anonymous-only).
- Reference codes look like `PRY-7K2MQ` / `AST-9XH4D`.
- The Data Privacy text is sample wording - have a DPO/lawyer review it before real use.
=======
# jchurchkiosk
>>>>>>> 74f0fd01b7b795c69847945757d4ea2bc0393460
