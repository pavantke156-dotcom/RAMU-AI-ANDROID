__version__ = "12.0.0"

from kivy.app import App
from kivy.lang import Builder
from kivy.properties import StringProperty, NumericProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.widget import Widget
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.graphics import Color, Ellipse, Line, Rectangle
from kivy.metrics import dp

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

KV = r"""
#:import dp kivy.metrics.dp

<NeonCore>:
    canvas:
        Color:
            rgba: 0.02, 0.78, 0.92, 0.10
        Ellipse:
            pos: self.center_x-self.core_radius*1.38, self.center_y-self.core_radius*1.38
            size: self.core_radius*2.76, self.core_radius*2.76
        Color:
            rgba: 0.05, 0.88, 1, 0.90
        Line:
            circle: (self.center_x, self.center_y, self.core_radius*1.22)
            width: dp(1.2)
        Color:
            rgba: 0.05, 0.95, 1, 0.55
        Line:
            circle: (self.center_x, self.center_y, self.core_radius*0.98)
            width: dp(2)
        Color:
            rgba: 0.15, 0.90, 1, 0.95
        Ellipse:
            pos: self.center_x-self.core_radius*0.55, self.center_y-self.core_radius*0.55
            size: self.core_radius*1.1, self.core_radius*1.1
        Color:
            rgba: 0.70, 1, 1, 0.95
        Ellipse:
            pos: self.center_x-self.core_radius*0.16, self.center_y-self.core_radius*0.16
            size: self.core_radius*0.32, self.core_radius*0.32
        Color:
            rgba: 0.10, 0.90, 1, 0.9
        Line:
            points: [self.center_x, self.center_y+self.core_radius*1.5, self.center_x, self.center_y+self.core_radius*1.75]
            width: dp(2)
        Line:
            points: [self.center_x, self.center_y-self.core_radius*1.5, self.center_x, self.center_y-self.core_radius*1.75]
            width: dp(2)
        Line:
            points: [self.center_x-self.core_radius*1.5, self.center_y, self.center_x-self.core_radius*1.75, self.center_y]
            width: dp(2)
        Line:
            points: [self.center_x+self.core_radius*1.5, self.center_y, self.center_x+self.core_radius*1.75, self.center_y]
            width: dp(2)

<RamuRoot>:
    orientation: "vertical"
    padding: dp(12)
    spacing: dp(8)
    canvas.before:
        Color:
            rgba: 0.008, 0.018, 0.045, 1
        Rectangle:
            pos: self.pos
            size: self.size

    BoxLayout:
        size_hint_y: None
        height: dp(42)
        Label:
            text: "RAMU"
            color: 0.05, 0.88, 1, 1
            bold: True
            font_size: "25sp"
            halign: "left"
        Label:
            text: "PERSONAL AI  /  V12"
            color: 0.35, 0.75, 0.86, 1
            font_size: "10sp"
            halign: "right"

    Label:
        text: "J A R V I S   M O D E"
        size_hint_y: None
        height: dp(22)
        color: 0.25, 0.88, 0.93, 1
        font_size: "12sp"

    NeonCore:
        id: core
        size_hint_y: 0.34

    Label:
        text: root.status
        size_hint_y: None
        height: dp(30)
        color: 0.35, 1, 0.91, 1
        bold: True
        font_size: "13sp"

    GridLayout:
        cols: 2
        size_hint_y: None
        height: dp(66)
        spacing: dp(7)
        Label:
            text: "SYSTEM\\n" + root.system_state
            color: 0.35, 0.82, 0.94, 1
            font_size: "11sp"
            canvas.before:
                Color:
                    rgba: 0.02, 0.10, 0.17, 0.95
                RoundedRectangle:
                    pos: self.pos
                    size: self.size
                    radius: [dp(8)]
        Label:
            text: "PRIVACY\\n" + root.privacy_state
            color: 0.35, 1, 0.78, 1
            font_size: "11sp"
            canvas.before:
                Color:
                    rgba: 0.02, 0.10, 0.17, 0.95
                RoundedRectangle:
                    pos: self.pos
                    size: self.size
                    radius: [dp(8)]

    Label:
        text: "ACTIVITY LOG"
        size_hint_y: None
        height: dp(20)
        color: 0.12, 0.78, 0.91, 1
        font_size: "11sp"
        halign: "left"

    ScrollView:
        do_scroll_x: False
        bar_width: dp(3)
        Label:
            text: root.chat_text
            text_size: self.width-dp(12), None
            size_hint_y: None
            height: max(self.texture_size[1]+dp(16), dp(60))
            valign: "top"
            halign: "left"
            color: 0.78, 0.91, 0.98, 1
            font_size: "13sp"
            padding: dp(5), dp(5)

    TextInput:
        id: message
        hint_text: "Enter a command..."
        multiline: False
        size_hint_y: None
        height: dp(46)
        background_normal: ""
        background_active: ""
        background_color: 0.04, 0.10, 0.17, 1
        foreground_color: 0.9, 0.98, 1, 1
        cursor_color: 0.1, 0.9, 1, 1
        hint_text_color: 0.35, 0.62, 0.72, 1

    BoxLayout:
        size_hint_y: None
        height: dp(48)
        spacing: dp(8)
        Button:
            text: "SEND COMMAND"
            background_normal: ""
            background_color: 0.02, 0.38, 0.52, 1
            on_release: root.send_text(message.text); message.text = ""
        Button:
            text: "◉  SPEAK"
            background_normal: ""
            background_color: 0.02, 0.48, 0.56, 1
            on_release: root.start_voice_input()

    Label:
        text: "LOCAL-FIRST  •  NO DATA SHARING WITHOUT PERMISSION"
        size_hint_y: None
        height: dp(20)
        color: 0.25, 0.63, 0.72, 1
        font_size: "9sp"
"""

class NeonCore(Widget):
    core_radius = NumericProperty(dp(34))
    _phase = 0

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        Clock.schedule_interval(self._pulse, 1 / 18)

    def _pulse(self, dt):
        import math
        self._phase += 0.07
        self.core_radius = dp(34) + dp(2.5) * (0.5 + 0.5 * math.sin(self._phase))


class RamuRoot(BoxLayout):
    status = StringProperty("SYSTEM ONLINE  •  READY")
    system_state = StringProperty("STANDBY")
    privacy_state = StringProperty("LOCAL MODE")
    chat_text = StringProperty(
        "RAMU: Welcome back. JARVIS interface initialized.\\n"
        "RAMU: Your V11 Android speech input is retained.\\n"
        "RAMU: Offline task execution and spoken AI replies are upcoming features."
    )

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._result_handler_registered = False

    def send_text(self, message):
        message = (message or "").strip()
        if not message:
            return
        self.chat_text += "\\n\\nYOU: " + message
        self.chat_text += "\\nRAMU: Command received. The task engine will be added in a later version."
        self.status = "COMMAND RECEIVED"
        self.system_state = "READY"

    def start_voice_input(self):
        if not ANDROID:
            self.status = "VOICE INPUT REQUIRES ANDROID"
            return
        self.status = "REQUESTING MICROPHONE..."
        self.system_state = "LISTENING"
        try:
            request_permissions([Permission.RECORD_AUDIO], self._on_permissions_result)
        except Exception as exc:
            self.status = "PERMISSION ERROR: " + str(exc)[:70]
            self.system_state = "STANDBY"

    def _on_permissions_result(self, permissions, grants):
        if not grants or not all(grants):
            Clock.schedule_once(lambda dt: self._set_status("MICROPHONE PERMISSION REQUIRED"), 0)
            return
        Clock.schedule_once(lambda dt: self._launch_android_speech_ui(), 0)

    def _set_status(self, value):
        self.status = value
        self.system_state = "STANDBY"

    def _launch_android_speech_ui(self):
        try:
            Intent = autoclass("android.content.Intent")
            RecognizerIntent = autoclass("android.speech.RecognizerIntent")
            if not self._result_handler_registered:
                activity.bind(on_activity_result=self._on_activity_result)
                self._result_handler_registered = True
            intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
            intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            intent.putExtra(RecognizerIntent.EXTRA_PROMPT, "Speak in Kannada or English")
            intent.putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 3)
            self.status = "OPENING VOICE INPUT..."
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            PythonActivity.mActivity.startActivityForResult(intent, REQUEST_SPEECH)
        except Exception as exc:
            self.status = "VOICE ERROR: " + str(exc)[:85]
            self.system_state = "STANDBY"

    def _on_activity_result(self, request_code, result_code, intent):
        if int(request_code) != REQUEST_SPEECH:
            return
        try:
            Activity = autoclass("android.app.Activity")
            if int(result_code) != int(Activity.RESULT_OK) or intent is None:
                Clock.schedule_once(lambda dt: self._set_status("VOICE INPUT CANCELLED"), 0)
                return
            RecognizerIntent = autoclass("android.speech.RecognizerIntent")
            matches = intent.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)
            phrase = str(matches.get(0)) if matches is not None and matches.size() > 0 else ""
            Clock.schedule_once(lambda dt: self.on_speech_result(phrase), 0)
        except Exception as exc:
            msg = str(exc)
            Clock.schedule_once(lambda dt: self._set_status("SPEECH RESULT ERROR: " + msg[:70]), 0)

    def on_speech_result(self, phrase):
        phrase = (phrase or "").strip()
        if not phrase:
            self.status = "NO SPEECH RECOGNIZED"
            self.system_state = "STANDBY"
            return
        self.chat_text += "\\n\\nYOU (VOICE): " + phrase
        self.chat_text += "\\nRAMU: I recognized your speech. Task execution and spoken replies are next."
        self.status = "SPEECH RECOGNIZED"
        self.system_state = "READY"
        self.ids.message.text = phrase


class RamuV12App(App):
    def build(self):
        self.title = "RAMU AI - JARVIS MODE"
        Window.clearcolor = (0.008, 0.018, 0.045, 1)
        Window.softinput_mode = "below_target"
        Builder.load_string(KV)
        return RamuRoot()


if __name__ == "__main__":
    RamuV12App().run()
