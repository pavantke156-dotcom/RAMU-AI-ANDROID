__version__ = "8.0.0"

from kivy.app import App
from kivy.lang import Builder
from kivy.properties import StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.core.window import Window

KV = """
<RamuRoot>:
    orientation: "vertical"
    padding: "16dp"
    spacing: "10dp"
    canvas.before:
        Color:
            rgba: 0.025, 0.045, 0.10, 1
        Rectangle:
            pos: self.pos
            size: self.size
    Label:
        text: "R A M U   A I"
        font_size: "28sp"
        bold: True
        color: 0.1, 0.85, 1, 1
        size_hint_y: None
        height: "64dp"
    Label:
        text: "PERSONAL ASSISTANT | V8"
        color: 0.55, 0.75, 0.9, 1
        size_hint_y: None
        height: "28dp"
    Label:
        text: root.status
        color: 0.5, 0.95, 0.9, 1
        size_hint_y: None
        height: "40dp"
    ScrollView:
        do_scroll_x: False
        Label:
            text: root.chat_text
            text_size: self.width - dp(16), None
            size_hint_y: None
            height: self.texture_size[1] + dp(24)
            valign: "top"
            halign: "left"
            color: 0.9, 0.95, 1, 1
            padding: dp(8), dp(8)
    TextInput:
        id: message
        hint_text: "Type a message..."
        multiline: False
        size_hint_y: None
        height: "52dp"
    BoxLayout:
        size_hint_y: None
        height: "52dp"
        spacing: "8dp"
        Button:
            text: "SEND"
            on_release: root.send_text(message.text); message.text = ""
        Button:
            text: "VOICE TEST"
            on_release: root.voice_test()
    Label:
        text: "Android APK foundation – native voice integration comes next."
        font_size: "11sp"
        color: 0.45, 0.65, 0.78, 1
        size_hint_y: None
        height: "34dp"
"""

class RamuRoot(BoxLayout):
    status = StringProperty("SYSTEM READY")
    chat_text = StringProperty(
        "RAMU: Hello! I am Ramu V8.\\n"
        "RAMU: This is the Android APK foundation.\\n"
        "RAMU: Native voice recognition will be added next."
    )

    def send_text(self, message):
        message = (message or "").strip()
        if message:
            self.chat_text += "\\n\\nYOU: " + message
            self.chat_text += "\\nRAMU: Message received. AI connection comes in a later step."
            self.status = "TEXT CHAT UI TEST"

    def voice_test(self):
        self.status = "VOICE TEST BUTTON PRESSED"
        self.chat_text += "\\n\\nRAMU: Voice integration is the next development step."

class RamuV8App(App):
    def build(self):
        Window.softinput_mode = "below_target"
        Builder.load_string(KV)
        return RamuRoot()

if __name__ == "__main__":
    RamuV8App().run()
