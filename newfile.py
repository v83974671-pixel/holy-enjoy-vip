import time

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner

Window.clearcolor = (0.06, 0.06, 0.07, 1)

PASSWORDS = {
    "jasdmme": ("NON-VIP", 3600),
    "Lifetime-op99": ("VIP", 36000),
    "Prime-lifetime-owner": ("OWNER", None),
}

PENALTIES = {
    "NON-VIP": 3600,
    "VIP": 5,
    "OWNER": 0,
}

ACCOUNTS = [
    {"name": "DARK KING", "uid": "583920174628391"},
    {"name": "SHADOW", "uid": "729405183627194"},
    {"name": "SNIPER", "uid": "194827506391825"},
    {"name": "GHOST", "uid": "836105927413680"},
    {"name": "BLOOD X", "uid": "470192836501729"},
    {"name": "REAPER", "uid": "925173604829150"},
    {"name": "NIGHT WOLF", "uid": "618394720581637"},
    {"name": "HEADSHOT", "uid": "302857194630582"},
    {"name": "PHANTOM", "uid": "751920483617205"},
    {"name": "VENOM", "uid": "489216730584192"},
]


class AccountCard(BoxLayout):
    def __init__(self, account, app, **kwargs):
        super().__init__(
            orientation="vertical",
            size_hint_y=None,
            height=125,
            padding=10,
            spacing=5,
            **kwargs
        )

        self.account = account
        self.app = app

        self.add_widget(Label(
            text=f"[b]Name: {account['name']}[/b]",
            markup=True
        ))

        self.add_widget(Label(
            text=f"UID: {account['uid']}"
        ))

        self.status_label = Label(text="Status: OFF")
        self.add_widget(self.status_label)

        self.toggle_button = Button(
            text="ON / OFF",
            size_hint_y=None,
            height=38
        )
        self.toggle_button.bind(on_release=self.request_toggle)
        self.add_widget(self.toggle_button)

    def request_toggle(self, *_):
        uid = self.account["uid"]

        if self.app.active_uid == uid:
            self.app.active_uid = None
            self.app.user_role = None
            self.app.expiry_time = None
            self.app.update_cards()
            self.app.notify("ACC IS OFF")
            return

        if self.app.active_uid is not None:
            self.app.notify("One account is already ON!")
            return

        self.app.ask_password(self.account)

    def refresh_status(self):
        is_on = self.app.active_uid == self.account["uid"]
        self.status_label.text = (
            "Status: ON" if is_on else "Status: OFF"
        )


class HolyEnjoyVIP(App):
    def build(self):
        self.title = "HOLY ENJOY-VIP"

        self.active_uid = None
        self.user_role = None
        self.expiry_time = None
        self.notification_popup = None
        self.cards = []

        self.failed_attempts = 0
        self.lock_until = 0
        self.selected_role = "NON-VIP"

        root = BoxLayout(
            orientation="vertical",
            padding=12,
            spacing=8
        )

        root.add_widget(Label(
            text="[b]HOLY ENJOY-VIP[/b]",
            markup=True,
            font_size="24sp",
            size_hint_y=None,
            height=50
        ))

        root.add_widget(Label(
            text="[color=999999]CLEAN ACC[/color]",
            markup=True,
            size_hint_y=None,
            height=25
        ))

        self.status = Label(
            text="No account is ON",
            size_hint_y=None,
            height=30
        )
        root.add_widget(self.status)

        self.timer_label = Label(
            text="Access: --",
            size_hint_y=None,
            height=25
        )
        root.add_widget(self.timer_label)

        self.search = TextInput(
            hint_text="Search name or UID...",
            multiline=False,
            size_hint_y=None,
            height=42
        )
        self.search.bind(text=self.search_accounts)
        root.add_widget(self.search)

        self.scroll = ScrollView()

        self.account_list = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            spacing=8
        )
        self.account_list.bind(
            minimum_height=self.account_list.setter("height")
        )

        self.scroll.add_widget(self.account_list)
        root.add_widget(self.scroll)

        root.add_widget(Label(
            text="Creator: Enjoy-VIP | DEMO VERSION",
            size_hint_y=None,
            height=30
        ))

        self.show_accounts()

        Clock.schedule_interval(self.update_timer, 1)

        return root

    def show_accounts(self, query=""):
        self.account_list.clear_widgets()
        self.cards = []

        for account in ACCOUNTS:
            name = account["name"].lower()
            uid = account["uid"]

            if query.lower() not in name and query not in uid:
                continue

            card = AccountCard(account, self)
            self.cards.append(card)
            self.account_list.add_widget(card)

        self.update_cards()

    def search_accounts(self, instance, value):
        self.show_accounts(value)

    def update_cards(self):
        for card in self.cards:
            card.refresh_status()

        self.status.text = (
            "One demo account is ON"
            if self.active_uid else "No account is ON"
        )

    def ask_password(self, account):
        content = BoxLayout(
            orientation="vertical",
            padding=12,
            spacing=10
        )

        content.add_widget(Label(text="Select demo role:"))

        role_spinner = Spinner(
            text="NON-VIP",
            values=("NON-VIP", "VIP", "OWNER"),
            size_hint_y=None,
            height=42
        )
        content.add_widget(role_spinner)

        content.add_widget(Label(text="Enter demo password:"))

        password_input = TextInput(
            password=True,
            multiline=False,
            size_hint_y=None,
            height=42
        )
        content.add_widget(password_input)

        buttons = BoxLayout(
            size_hint_y=None,
            height=42,
            spacing=8
        )

        popup = Popup(
            title="DEMO ACCESS",
            content=content,
            size_hint=(0.85, 0.5),
            auto_dismiss=False
        )

        def check_password(_):
            if time.time() < self.lock_until:
                remaining = int(self.lock_until - time.time())
                self.notify(f"Locked. Wait {remaining} seconds.")
                return

            selected_role = role_spinner.text
            password = password_input.text

            if password not in PASSWORDS:
                self.failed_attempts += 1

                if self.failed_attempts >= 2:
                    penalty = PENALTIES[selected_role]
                    self.failed_attempts = 0

                    if penalty > 0:
                        self.lock_until = time.time() + penalty
                        popup.dismiss()
                        self.notify(
                            f"{selected_role} locked for {penalty} seconds."
                        )
                    else:
                        self.notify("OWNER: No lockout.")
                else:
                    self.notify("Wrong password! One attempt left.")

                return

            role, duration = PASSWORDS[password]

            if role != selected_role:
                self.notify("Selected role does not match password.")
                return

            if self.active_uid is not None:
                self.notify("One account is already ON!")
                popup.dismiss()
                return

            self.failed_attempts = 0
            self.lock_until = 0
            self.active_uid = account["uid"]
            self.user_role = role

            self.expiry_time = (
                None if duration is None
                else time.time() + duration
            )

            popup.dismiss()
            self.update_cards()
            self.notify("ACC IS ON")

        login_button = Button(text="LOGIN")
        cancel_button = Button(text="CANCEL")

        login_button.bind(on_release=check_password)
        cancel_button.bind(on_release=lambda *_: popup.dismiss())

        buttons.add_widget(login_button)
        buttons.add_widget(cancel_button)
        content.add_widget(buttons)

        popup.open()

    def update_timer(self, dt):
        if self.active_uid is None:
            self.timer_label.text = "Access: --"
            return

        if self.expiry_time is None:
            self.timer_label.text = "OWNER: LIFETIME"
            return

        remaining = int(self.expiry_time - time.time())

        if remaining <= 0:
            self.active_uid = None
            self.user_role = None
            self.expiry_time = None
            self.update_cards()
            self.timer_label.text = "Access: EXPIRED"
            self.notify("Access expired. Account is OFF.")
            return

        hours = remaining // 3600
        minutes = (remaining % 3600) // 60
        seconds = remaining % 60

        self.timer_label.text = (
            f"{self.user_role}: "
            f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        )

    def notify(self, message):
        if self.notification_popup:
            self.notification_popup.dismiss()

        popup = Popup(
            title="NOTIFICATION",
            content=Label(text=message),
            size_hint=(0.75, 0.22),
            auto_dismiss=True
        )

        self.notification_popup = popup
        popup.open()

        Clock.schedule_once(
            lambda dt: popup.dismiss(),
            30
        )


if __name__ == "__main__":
    HolyEnjoyVIP().run()