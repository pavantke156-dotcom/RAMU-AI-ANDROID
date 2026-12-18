__version__ = "11.0.0"

from kivy.app import App
from kivy.lang import Builder
from kivy.properties import StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.core.window import Window
from kivy.clock import Clock

ANDROID = False
try:
    from android.permissions import request_permissions, Permission
    from android import activity
    from jnius import autoclass
    ANDROID = True
except Exception:
    request_permissions = None
    Permission = None
    activity = None
    autoclass = None

REQUEST_SPEECH = 731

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
        text: "PERSONAL ASSISTANT | V11"
        color: 0.55, 0.75, 0.9, 1
        size_hint_y: None
        height: "28dp"
    Label:
        text: root.status
        color: 0.5, 0.95, 0.9, 1
        size_hint_y: None
        height: "48dp"
        halign: "center"
        valign: "middle"
        text_size: self.size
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
        hint_text: "Type or dictate a message..."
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
            text: "SPEAK"
            on_release: root.start_voice_input()
    Label:
        text: "Speak Kannada or English using Android speech input."
        font_size: "10sp"
        color: 0.45, 0.65, 0.78, 1
        size_hint_y: None
        height: "34dp"
"""

class RamuRoot(BoxLayout):
    status = StringProperty("SYSTEM READY")
    chat_text = StringProperty(
        "RAMU: Hello! I am Ramu V11.\\n"
        "RAMU: Tap SPEAK to open Android voice input.\\n"
        "RAMU: Try Kannada or English."
    )

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._result_handler_registered = False

    def send_text(self, message):
        message = (message or "").strip()
        if message:
            self.chat_text += "\\n\\nYOU: " + message
            self.chat_text += "\\nRAMU: Message received. AI answers will be added later."
            self.status = "MESSAGE RECEIVED"

    def start_voice_input(self):
        if not ANDROID:
            self.status = "Voice input is available in the Android APK."
            return
        self.status = "REQUESTING MICROPHONE PERMISSION..."
        try:
            request_permissions([Permission.RECORD_AUDIO], self._on_permissions_result)
        except Exception as exc:
            self.status = "Permission request failed: " + str(exc)[:100]

    def _on_permissions_result(self, permissions, grants):
        if not grants or not all(grants):
            Clock.schedule_once(
                lambda dt: setattr(self, "status", "Microphone permission is required."),
                0
            )
            return
        Clock.schedule_once(lambda dt: self._launch_android_speech_ui(), 0)

    def _launch_android_speech_ui(self):
        try:
            Intent = autoclass("android.content.Intent")
            RecognizerIntent = autoclass("android.speech.RecognizerIntent")

            # python-for-android exposes Android activity-result callbacks
            # through android.activity, not through PythonActivity.bind().
            if not self._result_handler_registered:
                activity.bind(on_activity_result=self._on_activity_result)
                self._result_handler_registered = True

            intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
            intent.putExtra(
                RecognizerIntent.EXTRA_LANGUAGE_MODEL,
                RecognizerIntent.LANGUAGE_MODEL_FREE_FORM
            )
            intent.putExtra(
                RecognizerIntent.EXTRA_PROMPT,
                "Speak in Kannada or English"
            )
            intent.putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 3)

            # Keep locale unspecified so the installed Android speech service
            # can use its configured language selection/auto-detection.
            self.status = "OPENING ANDROID VOICE INPUT..."
            from jnius import autoclass as get_class
            PythonActivity = get_class("org.kivy.android.PythonActivity")
            PythonActivity.mActivity.startActivityForResult(intent, REQUEST_SPEECH)

        except Exception as exc:
            self.status = "Could not open Android voice input: " + str(exc)[:110]

    def _on_activity_result(self, request_code, result_code, intent):
        if int(request_code) != REQUEST_SPEECH:
            return
        try:
            Activity = autoclass("android.app.Activity")
            if int(result_code) != int(Activity.RESULT_OK) or intent is None:
                Clock.schedule_once(
                    lambda dt: setattr(self, "status", "Voice input cancelled. Tap SPEAK to retry."),
                    0
                )
                return

            RecognizerIntent = autoclass("android.speech.RecognizerIntent")
            matches = intent.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)
            phrase = str(matches.get(0)) if matches is not None and matches.size() > 0 else ""
            Clock.schedule_once(lambda dt: self.on_speech_result(phrase), 0)

        except Exception as exc:
            msg = str(exc)
            Clock.schedule_once(
                lambda dt: setattr(self, "status", "Could not read speech result: " + msg[:100]),
                0
            )

    def on_speech_result(self, phrase):
        phrase = (phrase or "").strip()
        if not phrase:
            self.status = "No speech recognized. Tap SPEAK and try again."
            return
        self.chat_text += "\\n\\nYOU (VOICE): " + phrase
        self.chat_text += "\\nRAMU: I recognized your speech. AI answers and spoken replies come next."
        self.status = "SPEECH RECOGNIZED"
        self.ids.message.text = phrase


class RamuV11App(App):
    def build(self):
        self.title = "RAMU AI - PERSONAL ASSISTANT"
        Window.clearcolor = (0.025, 0.045, 0.10, 1)
        Window.softinput_mode = "below_target"
        Builder.load_string(KV)
        return RamuRoot()

if __name__ == "__main__":
    RamuV11App().run()
