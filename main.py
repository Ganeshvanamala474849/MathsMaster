__version__ = "1.0.0"
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.core.window import Window

Window.clearcolor = (0.06, 0.10, 0.20, 1)


class MathsMaster(App):

    def build(self):

        self.layout = BoxLayout(
            orientation="vertical",
            padding=20,
            spacing=15
        )

        title = Label(
            text="[b]MATHS MASTER[/b]",
            markup=True,
            font_size="30sp",
            size_hint=(1, 0.18)
        )
        self.layout.add_widget(title)

        subtitle = Label(
            text="LEARN • CALCULATE • EXPLORE",
            font_size="14sp",
            size_hint=(1, 0.10)
        )
        self.layout.add_widget(subtitle)

        categories = [
            "BASIC CALCULATOR",
            "2D SHAPES",
            "3D SHAPES",
            "ALGEBRA"
        ]

        for category in categories:

            button = Button(
                text=category,
                font_size="18sp",
                size_hint=(1, 0.15),
                background_normal="",
                background_color=(0.12, 0.35, 0.75, 1)
            )

            self.layout.add_widget(button)

        footer = Label(
            text="MATHS MASTER - SCHOOL PROJECT",
            font_size="12sp",
            size_hint=(1, 0.10)
        )

        self.layout.add_widget(footer)

        return self.layout


MathsMaster().run()
