import os
import platform

from kivy.app import App
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle, RoundedRectangle

try:
    from weather_api import get_weather_data
except ModuleNotFoundError:
    from src.weather_api import get_weather_data

# Mappatura simboli di riepilogo meteo Open-Meteo
WEATHER_EMOJIS = {
    "Cielo sereno": "☀",
    "Prevalentemente sereno": "⛅",
    "Parzialmente nuvoloso": "⛅",
    "Nuvoloso": "☁",
    "Nebbia": "🌫",
    "Nebbia con brina": "🌫",
    "Pioggia leggera": "☔",
    "Pioggia moderata": "☔",
    "Pioggia intensa": "☔",
    "Pioggia ghiacciata leggera": "❄",
    "Pioggia ghiacciata intensa": "❄",
    "Rovesci leggeri": "☔",
    "Rovesci moderati": "☔",
    "Rovesci violenti": "⚡",
    "Nevicate leggere": "❄",
    "Nevicate intense": "❄",
    "Temporale": "⚡",
    "Temporale con grandine leggera": "⚡",
    "Temporale con grandine intensa": "⚡",
    "Granelli di neve": "❄",
}

WEATHER_ICON_FALLBACK = {
    "Cielo sereno": "Sole",
    "Prevalentemente sereno": "Parz. sereno",
    "Parzialmente nuvoloso": "Parz. nuvoloso",
    "Nuvoloso": "Nuvoloso",
    "Nebbia": "Nebbia",
    "Nebbia con brina": "Nebbia",
    "Pioggia leggera": "Pioggia",
    "Pioggia moderata": "Pioggia",
    "Pioggia intensa": "Pioggia",
    "Pioggia ghiacciata leggera": "Neve/Pioggia",
    "Pioggia ghiacciata intensa": "Neve/Pioggia",
    "Rovesci leggeri": "Rovesci",
    "Rovesci moderati": "Rovesci",
    "Rovesci violenti": "Temporale",
    "Nevicate leggere": "Neve",
    "Nevicate intense": "Neve",
    "Temporale": "Temporale",
    "Temporale con grandine leggera": "Temporale",
    "Temporale con grandine intensa": "Temporale",
    "Granelli di neve": "Neve",
}

ICON_FONT = None
if platform.system() == "Windows":
    possible_fonts = [
        r"C:\Windows\Fonts\seguiemj.ttf",
        r"C:\Windows\Fonts\seguisym.ttf",
        r"C:\Windows\Fonts\Segoe UI Emoji.ttf",
    ]
elif platform.system() == "Darwin":
    possible_fonts = [
        "/System/Library/Fonts/Apple Color Emoji.ttc",
        "/System/Library/Fonts/Apple Color Emoji.ttf",
    ]
else:
    possible_fonts = [
        "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",
        "/usr/share/fonts/truetype/noto/NotoEmoji-Regular.ttf",
    ]
for f in possible_fonts:
    if os.path.exists(f):
        ICON_FONT = f
        break

class WeatherCard(BoxLayout):
    def __init__(self, city, data, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.size_hint = (1, None)
        self.height = dp(320)
        self.padding = dp(20)
        self.spacing = dp(12)

        with self.canvas.before:
            Color(0, 0, 0, 0.05)
            self.shadow = RoundedRectangle(size=(self.size[0], self.size[1]), pos=(self.pos[0], self.pos[1] - dp(5)), radius=[dp(24)])
            Color(1, 1, 1, 1)
            self.rect = RoundedRectangle(size=self.size, pos=self.pos, radius=[dp(24)])
        self.bind(size=self._update_rect, pos=self._update_rect)

        header = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(60), spacing=dp(10))
        title_block = BoxLayout(orientation='vertical', size_hint_x=0.75, spacing=dp(6))
        title = Label(text=city.title(), font_size=dp(20), bold=True, color=(0.12, 0.2, 0.35, 1), halign='left', valign='middle')
        title.bind(size=title.setter('text_size'))
        title_block.add_widget(title)

        if data and not (isinstance(data, dict) and "error" in data):
            current = data['current']
            weather_name = current['weather']
            summary_icon = WEATHER_EMOJIS.get(weather_name, "")
            if ICON_FONT and summary_icon:
                summary_text = f"{summary_icon}  {weather_name}"
                summary_font = ICON_FONT
            else:
                summary_text = WEATHER_ICON_FALLBACK.get(weather_name, weather_name)
                summary_font = None
            summary = Label(text=summary_text, font_name=summary_font, font_size=dp(14), color=(0.35, 0.5, 0.68, 1), halign='left', valign='middle')
            summary.bind(size=summary.setter('text_size'))
            title_block.add_widget(summary)
        else:
            title_block.add_widget(Label(text="", size_hint_y=None, height=dp(0)))

        header.add_widget(title_block)
        self.add_widget(header)

        if data and not (isinstance(data, dict) and "error" in data):
            current = data["current"]
            weather_box = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(90), spacing=dp(18))

            icon_text = WEATHER_EMOJIS.get(current['weather'], "")
            if ICON_FONT and icon_text:
                icon_label = Label(text=icon_text, font_name=ICON_FONT, font_size=dp(42), size_hint_x=None, width=dp(90), color=(0.2, 0.4, 0.7, 1))
            else:
                icon_label = Label(text=WEATHER_ICON_FALLBACK.get(current['weather'], current['weather']), font_size=dp(16), size_hint_x=None, width=dp(90), color=(0.2, 0.4, 0.7, 1), halign='center', valign='middle')
                icon_label.bind(size=icon_label.setter('text_size'))
            weather_box.add_widget(icon_label)

            temp_layout = BoxLayout(orientation='vertical', spacing=dp(6))
            temp = Label(text=f"{current['temperature']}°C", font_size=dp(46), bold=True, color=(0.12, 0.28, 0.55, 1))
            temp_layout.add_widget(temp)
            weather_desc = Label(text=current['weather'], font_size=dp(15), color=(0.35, 0.45, 0.6, 1), size_hint_y=None, height=dp(22))
            temp_layout.add_widget(weather_desc)
            weather_box.add_widget(temp_layout)

            self.add_widget(weather_box)

            stats_row = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(42), spacing=dp(16))
            stats = [
                ("U", f"{current.get('humidity', 'N/A')}%", "Umidità"),
                ("W", f"{current['windspeed']} km/h", "Vento"),
                ("P", f"{current.get('precipitation', 'N/A')} mm", "Pioggia"),
            ]
            for icon, value, label_text in stats:
                container = BoxLayout(orientation='vertical', size_hint_x=1, spacing=dp(2))
                stat_icon = Label(text=icon, font_size=dp(18), color=(0.22, 0.42, 0.74, 1), size_hint_y=None, height=dp(20))
                stat_value = Label(text=value, font_size=dp(13), color=(0.27, 0.35, 0.53, 1), size_hint_y=None, height=dp(18))
                stat_label = Label(text=label_text, font_size=dp(12), color=(0.48, 0.56, 0.72, 1), size_hint_y=None, height=dp(16))
                stat_icon.bind(size=stat_icon.setter('text_size'))
                stat_value.bind(size=stat_value.setter('text_size'))
                stat_label.bind(size=stat_label.setter('text_size'))
                container.add_widget(stat_icon)
                container.add_widget(stat_value)
                container.add_widget(stat_label)
                stats_row.add_widget(container)
            self.add_widget(stats_row)

            if data["forecast"] and len(data["forecast"]) > 1:
                tomorrow = data["forecast"][1]
                forecast = Label(text=f"Domani: {tomorrow['temp_min']}° - {tomorrow['temp_max']}°", font_size=dp(14), color=(0.45, 0.55, 0.7, 1), size_hint_y=None, height=dp(24))
                self.add_widget(forecast)
        else:
            error_text = None
            if isinstance(data, dict) and "error" in data:
                error_text = data["error"]
            else:
                error_text = f"Città non trovata: {city.title()}"
            error = Label(text=error_text, font_size=dp(16), color=(0.9, 0.28, 0.28, 1), bold=True)
            self.add_widget(error)

    def _update_rect(self, instance, value):
        self.shadow.pos = (instance.pos[0], instance.pos[1] - dp(5))
        self.shadow.size = instance.size
        self.rect.pos = instance.pos
        self.rect.size = instance.size

class WeatherApp(App):
    def build(self):
        Window.size = (1200, 720)
        self.title = "Weather App"

        self.root = FloatLayout()

        with self.root.canvas.before:
            Color(0.94, 0.96, 0.98, 1)
            self.bg_rect = Rectangle(size=Window.size, pos=(0, 0))
        self.root.bind(size=self._update_bg, pos=self._update_bg)

        self.header = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(100), padding=dp(14), spacing=dp(6))
        with self.header.canvas.before:
            Color(0.19, 0.44, 0.78, 1)
            self.header_bg = RoundedRectangle(size=self.header.size, pos=self.header.pos, radius=[dp(24)])
        self.header.bind(size=self._update_header_bg, pos=self._update_header_bg)

        title_text = Label(text="Weather App", font_size=dp(34), bold=True, color=(1, 1, 1, 1), halign='left', valign='middle')
        title_text.bind(size=title_text.setter('text_size'))
        subtitle = Label(text="Inserisci la città", font_size=dp(16), color=(0.9, 0.95, 1, 1), halign='left', valign='middle')
        subtitle.bind(size=subtitle.setter('text_size'))
        self.header.add_widget(title_text)
        self.header.add_widget(subtitle)

        self.search_container = BoxLayout(size_hint_y=None, height=dp(90), padding=dp(18), spacing=dp(15))
        with self.search_container.canvas.before:
            Color(1, 1, 1, 1)
            self.search_bg = RoundedRectangle(size=self.search_container.size, pos=self.search_container.pos, radius=[dp(24)])
        self.search_container.bind(size=self._update_search_bg, pos=self._update_search_bg)

        self.city_input = TextInput(
            hint_text="Es. Milano, Roma, Paris",
            multiline=False,
            size_hint_x=0.78,
            font_size=dp(16),
            background_color=(0.97, 0.97, 0.98, 1),
            foreground_color=(0.12, 0.18, 0.32, 1),
            padding=[dp(20), dp(18), dp(20), dp(18)],
            background_normal=''
        )
        self.search_container.add_widget(self.city_input)

        button_text = "🔍" if ICON_FONT else "Cerca"
        button_font = ICON_FONT if ICON_FONT else None
        search_button = Button(
            text=button_text,
            font_name=button_font,
            size_hint_x=0.22,
            background_normal='',
            background_color=(0.16, 0.53, 0.88, 1),
            color=(1, 1, 1, 1),
            font_size=dp(24),
            bold=True,
            border=(0, 0, 0, 0)
        )
        search_button.bind(on_press=self.on_search)
        self.search_container.add_widget(search_button)

        self.results_screen = None
        self.results_layout = None

        self._build_search_screen()
        self.show_search_screen()

        return self.root

    def _update_bg(self, instance, value):
        self.bg_rect.size = Window.size

    def _update_header_bg(self, instance, value):
        self.header_bg.pos = instance.pos
        self.header_bg.size = instance.size

    def _update_search_bg(self, instance, value):
        self.search_bg.pos = instance.pos
        self.search_bg.size = instance.size

    def _build_search_screen(self):
        self.search_screen = BoxLayout(orientation='vertical', spacing=dp(10), size_hint=(1, None), height=dp(234), pos_hint={'top': 1})
        self.search_screen.add_widget(self.header)
        self.search_screen.add_widget(self.search_container)

        self.search_error_label = Label(
            text="",
            font_size=dp(14),
            color=(0.9, 0.28, 0.28, 1),
            size_hint_y=None,
            height=dp(24),
            halign='left',
            valign='middle'
        )
        self.search_error_label.bind(size=self.search_error_label.setter('text_size'))
        self.search_screen.add_widget(self.search_error_label)

    def _build_results_screen(self):
        self.results_screen = BoxLayout(orientation='vertical', spacing=dp(18), padding=[0, 0, 0, 0])

        results_header = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(60), spacing=dp(15))
        back_text = "🔙" if ICON_FONT else "←"
        back_button = Button(
            text=back_text,
            font_name=ICON_FONT if ICON_FONT else None,
            size_hint_x=None,
            width=dp(70),
            background_normal='',
            background_color=(0.16, 0.53, 0.88, 1),
            color=(1, 1, 1, 1),
            font_size=dp(28),
            bold=True,
            border=(0, 0, 0, 0)
        )
        back_button.bind(on_press=lambda *_: self.show_search_screen())
        results_header.add_widget(back_button)

        results_title = Label(text="Previsioni", font_size=dp(22), bold=True, color=(0.12, 0.2, 0.35, 1), halign='left', valign='middle')
        results_title.bind(size=results_title.setter('text_size'))
        results_header.add_widget(results_title)

        self.results_screen.add_widget(results_header)

        self.results_scroll = ScrollView(size_hint=(1, 1), bar_width=dp(10), scroll_type=['bars', 'content'])
        self.results_layout = GridLayout(cols=1, spacing=dp(18), size_hint_y=None, padding=[dp(6), dp(6), dp(6), dp(6)])
        self.results_layout.bind(minimum_height=self.results_layout.setter('height'))
        self.results_scroll.add_widget(self.results_layout)
        self.results_screen.add_widget(self.results_scroll)

    def show_search_screen(self):
        self.root.clear_widgets()
        self.root.add_widget(self.search_screen)
        self.search_error_label.text = ""
        self.city_input.focus = True

    def show_results_screen(self, cities, weather_results):
        if self.results_screen is None:
            self._build_results_screen()

        self.results_layout.clear_widgets()
        for city, weather_data in zip(cities, weather_results):
            card = WeatherCard(city, weather_data)
            self.results_layout.add_widget(card)

        self.root.clear_widgets()
        self.root.add_widget(self.results_screen)

    def clear_results(self):
        if hasattr(self, 'results_layout') and self.results_layout:
            self.results_layout.clear_widgets()

    def show_error(self, message):
        if hasattr(self, 'search_error_label'):
            self.search_error_label.text = message
        elif hasattr(self, 'results_layout') and self.results_layout:
            self.clear_results()
            error_label = Label(text=message, font_size=dp(16), color=(0.9, 0.3, 0.3, 1), bold=True)
            self.results_layout.add_widget(error_label)

    def on_search(self, instance):
        cities_text = self.city_input.text.strip()
        if not cities_text:
            self.show_error("Inserisci almeno una città valida.")
            return

        cities = [city.strip() for city in cities_text.split(',') if city.strip()]
        if not cities:
            self.show_error("Nessuna città valida inserita.")
            return

        weather_results = []
        for city in cities[:5]:  # Limita a 5 per layout a colonna singola
            weather_data = get_weather_data(city)
            weather_results.append(weather_data)

        self.show_results_screen(cities[:5], weather_results)

if __name__ == "__main__":
    WeatherApp().run()