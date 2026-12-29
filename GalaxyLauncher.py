"""
Galaxy Launcher — UI Prototype
Purple × Black • Landscape-first • Python/Kivy

This is a visual prototype, not a replacement for Fold Craft Launcher's
Minecraft runtime. The Launch button is intentionally a demo action.
"""

from kivy.config import Config
Config.set("graphics", "width", "1280")
Config.set("graphics", "height", "720")
Config.set("graphics", "resizable", "1")

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle, RoundedRectangle, Line
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget


PURPLE = (0.55, 0.12, 1.0, 1)
PURPLE_LIGHT = (0.72, 0.43, 1.0, 1)
BG = (0.025, 0.018, 0.055, 1)
PANEL = (0.055, 0.035, 0.105, 0.94)
PANEL_2 = (0.085, 0.05, 0.15, 0.96)
TEXT = (0.96, 0.93, 1.0, 1)
MUTED = (0.68, 0.62, 0.78, 1)


class Backdrop(Widget):
    """A simple atmospheric backdrop; optionally replace with your own image."""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        with self.canvas:
            Color(*BG)
            self.rect = Rectangle(pos=self.pos, size=self.size)
            Color(0.13, 0.035, 0.25, 0.45)
            self.glow = RoundedRectangle(pos=(0, 0), size=(dp(520), dp(520)),
                                         radius=[dp(260)])
        self.bind(pos=self._update, size=self._update)

    def _update(self, *_):
        self.rect.pos, self.rect.size = self.pos, self.size
        self.glow.pos = (self.x + self.width * .42, self.y + self.height * .15)


class NeonButton(Button):
    def __init__(self, **kwargs):
        kwargs.setdefault("background_normal", "")
        kwargs.setdefault("background_down", "")
        kwargs.setdefault("background_color", (0, 0, 0, 0))
        kwargs.setdefault("color", TEXT)
        kwargs.setdefault("bold", True)
        super().__init__(**kwargs)
        self.bind(pos=self.draw_bg, size=self.draw_bg)
        self.draw_bg()

    def draw_bg(self, *_):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*(PURPLE if self.state == "down" else PANEL_2))
            RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(13)])
            Color(*PURPLE_LIGHT)
            Line(rounded_rectangle=(self.x, self.y, self.width, self.height, dp(13)),
                 width=1.15)


class Panel(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = "vertical"
        self.padding = dp(14)
        self.spacing = dp(8)
        with self.canvas.before:
            Color(*PANEL)
            self.bg = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(17)])
            Color(0.42, 0.13, 0.82, 0.85)
            self.border = Line(rounded_rectangle=(self.x, self.y, self.width,
                                                  self.height, dp(17)), width=1)
        self.bind(pos=self._draw, size=self._draw)

    def _draw(self, *_):
        self.bg.pos, self.bg.size = self.pos, self.size
        self.border.rounded_rectangle = (self.x, self.y, self.width, self.height, dp(17))


class GalaxyLauncherApp(App):
    title = "Galaxy Launcher"

    def build(self):
        Window.clearcolor = BG
        root = FloatLayout()
        root.add_widget(Backdrop())

        shell = BoxLayout(orientation="horizontal", spacing=dp(12),
                          padding=dp(12))
        root.add_widget(shell)

        # Left navigation rail
        nav = BoxLayout(orientation="vertical", size_hint_x=None,
                        width=dp(112), spacing=dp(7), padding=(0, dp(4)))
        logo = Label(text="[b][color=9B45FF]✦ G[/color][/b]",
                     markup=True, font_size="29sp", size_hint_y=None, height=dp(62))
        nav.add_widget(logo)

        self.nav_buttons = {}
        for name, glyph in [
            ("Home", "⌂"), ("Instances", "▣"), ("Mods", "✣"),
            ("Modpacks", "◇"), ("Addons", "▦"), ("Settings", "⚙"),
            ("About", "ⓘ")
        ]:
            b = Button(text=f"{glyph}\n{name}", markup=True,
                       font_size="14sp", color=TEXT,
                       background_normal="", background_down="",
                       background_color=(0.22, 0.06, 0.42, 0.9) if name == "Home" else (0, 0, 0, 0),
                       size_hint_y=1)
            b.bind(on_release=lambda inst, n=name: self.select_page(n))
            nav.add_widget(b)
            self.nav_buttons[name] = b
        shell.add_widget(nav)

        # Main content column
        main = BoxLayout(orientation="vertical", spacing=dp(10))
        shell.add_widget(main)

        top = BoxLayout(size_hint_y=None, height=dp(58), spacing=dp(10))
        title_box = BoxLayout(orientation="vertical")
        title_box.add_widget(Label(text="[b][color=BD8BFF]Galaxy Launcher[/color][/b]",
                                   markup=True, halign="left", valign="middle",
                                   font_size="23sp"))
        title_box.add_widget(Label(text="Minecraft Java Edition",
                                   color=MUTED, halign="left", font_size="12sp"))
        top.add_widget(title_box)
        top.add_widget(NeonButton(text="●  ONLINE", size_hint_x=None, width=dp(120)))
        top.add_widget(NeonButton(text="Discord", size_hint_x=None, width=dp(105)))
        main.add_widget(top)

        # Hero banner with Minecraft-world-inspired atmosphere
        hero = FloatLayout(size_hint_y=0.37)
        with hero.canvas.before:
            Color(0.075, 0.025, 0.15, 0.94)
            hero_bg = RoundedRectangle(pos=hero.pos, size=hero.size, radius=[dp(20)])
            Color(0.24, 0.07, 0.42, 0.45)
            hero_glow = Rectangle(pos=hero.pos, size=hero.size)
        hero.bind(pos=lambda w, *_: setattr(hero_bg, "pos", w.pos),
                  size=lambda w, *_: setattr(hero_bg, "size", w.size))
        hero.add_widget(Label(
            text="[b][color=EDE2FF]GALAXY LAUNCHER[/color][/b]\n"
                 "[i][color=C69AFF]Explore. Launch. Play.[/color][/i]\n"
                 "[size=13sp][color=C5B5D9]Your Minecraft worlds, one launch away.[/color][/size]",
            markup=True, halign="left", valign="middle",
            text_size=(Window.width * .55, None),
            pos_hint={"x": .045, "center_y": .56}, size_hint=(.68, .8)))
        hero.add_widget(NeonButton(text="▶   LAUNCH MINECRAFT",
                                   size_hint=(.29, .22),
                                   pos_hint={"x": .66, "y": .12},
                                   font_size="16sp",
                                   on_release=lambda *_: self.notice(
                                       "Prototype only",
                                       "The visual prototype is ready. Minecraft launching will be connected to FCL later.")))
        main.add_widget(hero)

        # Dashboard row
        cards = BoxLayout(spacing=dp(10), size_hint_y=.56)
        main.add_widget(cards)

        quick = Panel()
        quick.add_widget(Label(text="[b][color=C18AFF]⚡  QUICK LAUNCH[/color][/b]",
                               markup=True, size_hint_y=None, height=dp(30),
                               halign="left"))
        version_row = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        version_row.add_widget(Label(text="🟩   Minecraft 1.21.11", color=TEXT))
        version_row.add_widget(NeonButton(text="▾", size_hint_x=None, width=dp(48)))
        quick.add_widget(version_row)
        quick.add_widget(NeonButton(
            text="▶   LAUNCH MINECRAFT",
            size_hint_y=None, height=dp(54), font_size="16sp",
            on_release=lambda *_: self.notice(
                "Galaxy Launcher",
                "This is the UI prototype. FCL integration comes in a later step.")))
        quick.add_widget(Label(text="Profile: Default     •     Memory: Auto",
                               color=MUTED, font_size="12sp"))
        cards.add_widget(quick)

        news = Panel()
        news.add_widget(Label(text="[b][color=C18AFF]▣  NEWS[/color][/b]",
                              markup=True, size_hint_y=None, height=dp(30),
                              halign="left"))
        news.add_widget(Label(text="[b]Welcome to Galaxy Launcher[/b]\n"
                                   "A fresh purple-and-black home for Minecraft Java.\n\n"
                                   "[color=C69AFF]Project status: UI prototype[/color]",
                              markup=True, color=TEXT, halign="left",
                              valign="top"))
        news.add_widget(NeonButton(text="VIEW UPDATES  →",
                                  size_hint_y=None, height=dp(42),
                                  on_release=lambda *_: self.notice(
                                      "Updates", "No update feed is connected yet.")))
        cards.add_widget(news)

        account = Panel(size_hint_x=.78)
        account.add_widget(Label(text="[b][color=C18AFF]♙  ACCOUNT[/color][/b]",
                                 markup=True, size_hint_y=None, height=dp(30),
                                 halign="left"))
        account.add_widget(Label(text="[b]Player[/b]\n[color=AAA0BD]Offline[/color]",
                                 markup=True, color=TEXT, font_size="17sp"))
        account.add_widget(NeonButton(text="LOGIN",
                                      on_release=lambda *_: self.notice(
                                          "Account", "Microsoft account support will be connected through FCL.")))
        account.add_widget(NeonButton(text="MANAGE ACCOUNT",
                                      on_release=lambda *_: self.notice(
                                          "Account", "Account management is not connected in this prototype.")))
        cards.add_widget(account)

        footer = BoxLayout(size_hint_y=None, height=dp(25))
        footer.add_widget(Label(text="[color=9C55F5]✦ Galaxy Launcher[/color]   •   Powered by FCL",
                                markup=True, color=MUTED, halign="left",
                                font_size="11sp"))
        footer.add_widget(Label(text="LANDSCAPE UI PROTOTYPE  •  v0.1",
                                color=MUTED, halign="right", font_size="10sp"))
        main.add_widget(footer)

        return root

    def select_page(self, page):
        for name, button in self.nav_buttons.items():
            button.background_color = (0.22, 0.06, 0.42, 0.9) if name == page else (0, 0, 0, 0)
        if page != "Home":
            self.notice(page, f"{page} screen is planned. We're building the home screen first.")

    def notice(self, title, message):
        content = BoxLayout(orientation="vertical", spacing=dp(14), padding=dp(14))
        content.add_widget(Label(text=message, color=TEXT))
        close = NeonButton(text="GOT IT", size_hint_y=None, height=dp(44))
        content.add_widget(close)
        popup = Popup(title=title, content=content, size_hint=(.72, .42),
                      background_color=PANEL_2, title_color=PURPLE_LIGHT)
        close.bind(on_release=popup.dismiss)
        popup.open()


if __name__ == "__main__":
    GalaxyLauncherApp().run()
