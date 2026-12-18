__version__ = "19.0.0"

from kivy.app import App
from kivy.lang import Builder
from kivy.properties import StringProperty, NumericProperty, BooleanProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.widget import Widget
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.graphics import Color, Ellipse, Line, Rectangle
from kivy.metrics import dp
import re
import ast
import operator
from datetime import datetime

ANDROID = False
try:
    from android.permissions import request_permissions, Permission
    from android import activity
    from android.runnable import run_on_ui_thread
    from jnius import autoclass, PythonJavaClass, java_method
    ANDROID = True
except Exception:
    request_permissions = None
    Permission = None
    activity = None
    run_on_ui_thread = None
    autoclass = None
    PythonJavaClass = None
    java_method = None


if ANDROID:
    class RamuRecognitionListener(PythonJavaClass):
        __javainterfaces__ = ['android/speech/RecognitionListener']
        __javacontext__ = 'app'

        def __init__(self, owner):
            super().__init__()
            self.owner = owner

        @java_method('(Landroid/os/Bundle;)V')
        def onReadyForSpeech(self, params):
            Clock.schedule_once(lambda dt: self.owner._voice_status("LISTENING... SPEAK NOW"), 0)

        @java_method('()V')
        def onBeginningOfSpeech(self):
            Clock.schedule_once(lambda dt: self.owner._voice_status("HEARING YOUR VOICE..."), 0)

        @java_method('(F)V')
        def onRmsChanged(self, rmsdB):
            pass

        @java_method('([B)V')
        def onBufferReceived(self, buffer):
            pass

        @java_method('()V')
        def onEndOfSpeech(self):
            Clock.schedule_once(lambda dt: self.owner._voice_status("PROCESSING SPEECH..."), 0)

        @java_method('(I)V')
        def onError(self, error):
            Clock.schedule_once(lambda dt: self.owner._voice_error(error), 0)

        @java_method('(Landroid/os/Bundle;)V')
        def onResults(self, results):
            try:
                SpeechRecognizer = autoclass('android.speech.SpeechRecognizer')
                items = results.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)
                phrase = str(items.get(0)) if items is not None and items.size() > 0 else ''
            except Exception:
                phrase = ''
            Clock.schedule_once(lambda dt: self.owner.on_speech_result(phrase), 0)

        @java_method('(Landroid/os/Bundle;)V')
        def onPartialResults(self, partialResults):
            pass

        @java_method('(ILandroid/os/Bundle;)V')
        def onEvent(self, eventType, params):
            pass

    class RamuTTSInitListener(PythonJavaClass):
        __javainterfaces__ = ['android/speech/tts/TextToSpeech$OnInitListener']
        __javacontext__ = 'app'

        def __init__(self, owner):
            super().__init__()
            self.owner = owner

        @java_method('(I)V')
        def onInit(self, status):
            Clock.schedule_once(lambda dt: self.owner._tts_ready(status), 0)

else:
    RamuRecognitionListener = None
    RamuTTSInitListener = None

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
            text: "PERSONAL AI  /  V19"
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
            text: "SYSTEM\n" + root.system_state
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
            text: "PRIVACY\n" + root.privacy_state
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

    Button:
        text: root.wake_button_text
        size_hint_y: None
        height: dp(42)
        background_normal: ""
        background_color: (0.02, 0.48, 0.42, 1) if root.wake_mode_enabled else (0.02, 0.25, 0.38, 1)
        on_release: root.toggle_wake_word()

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
        text: "FOREGROUND LISTENING ONLY  •  STOP ANYTIME"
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
    wake_mode_enabled = BooleanProperty(False)
    awaiting_command = BooleanProperty(False)
    wake_button_text = StringProperty("ENABLE WAKE WORD:  RAMU")
    status = StringProperty("SYSTEM ONLINE  •  READY")
    system_state = StringProperty("STANDBY")
    privacy_state = StringProperty("LOCAL MODE")
    chat_text = StringProperty(
        "RAMU: Welcome back. JARVIS interface initialized.\n"
        "RAMU: Custom RAMU listening interface enabled in this build.\n"
        "RAMU: Say Ramu after enabling wake mode. Wake mode works only while this app is open."
    )

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._speech_recognizer = None
        self._recognition_listener = None
        self._tts = None
        self._tts_listener = None
        self._tts_available = False
        self._pending_speech = None
        self._wake_restart_event = None
        self._wake_retry_delay = 1.5
        if ANDROID:
            Clock.schedule_once(lambda dt: self._initialize_tts(), 1)

    def send_text(self, message):
        message = (message or "").strip()
        if not message:
            return
        self.chat_text += "\n\nYOU: " + message
        reply = self.handle_offline_command(message)
        self.chat_text += "\nRAMU: " + reply
        self.status = "COMMAND COMPLETED"
        self.system_state = "READY"
        self.speak_reply(reply)

    def handle_offline_command(self, message):
        text = message.strip().lower()
        now = datetime.now()

        if any(word in text for word in ("time", "ಸಮಯ", "ಗಂಟೆ")):
            return "The time is " + now.strftime("%I:%M %p") + "."

        if any(word in text for word in ("date", "today", "ದಿನಾಂಕ", "ಇವತ್ತು", "ಇಂದು")):
            return "Today is " + now.strftime("%A, %d %B %Y") + "."

        if text in ("hi", "hello", "hey", "ನಮಸ್ಕಾರ", "ಹಲೋ") or text.startswith(("hello ", "hi ")):
            return "Hello! I am Ramu. How can I help you?"

        if "how are you" in text or "ಹೇಗಿದ್ದೀಯ" in text:
            return "I am operating normally. Thank you for asking."

        if text.startswith(("calculate ", "what is ", "ನ ಲೆಕ್ಕ", "ಲೆಕ್ಕ")):
            candidate = text
            for prefix in ("calculate", "what is"):
                if candidate.startswith(prefix):
                    candidate = candidate[len(prefix):].strip()
            candidate = candidate.replace("×", "*").replace("÷", "/")
            candidate = candidate.replace(" plus ", "+").replace(" minus ", "-")
            candidate = candidate.replace(" multiplied by ", "*").replace(" times ", "*")
            candidate = candidate.replace(" divided by ", "/")
            if re.fullmatch(r"[0-9.()+*/% \-]+", candidate):
                try:
                    value = self._safe_calculate(candidate)
                    return "The answer is " + str(value) + "."
                except Exception:
                    return "I could not calculate that. Please check the expression."

        if re.fullmatch(r"[0-9.()+*/% \-]+", text):
            try:
                return "The answer is " + str(self._safe_calculate(text)) + "."
            except Exception:
                return "I could not calculate that. Please check the expression."

        return "I can currently help offline with time, date, simple calculations, and greetings."

    def _safe_calculate(self, expression):
        allowed = {
            ast.Add: operator.add, ast.Sub: operator.sub,
            ast.Mult: operator.mul, ast.Div: operator.truediv,
            ast.Mod: operator.mod, ast.USub: operator.neg,
            ast.UAdd: operator.pos
        }
        def evaluate(node):
            if isinstance(node, ast.Expression):
                return evaluate(node.body)
            if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
                return node.value
            if isinstance(node, ast.BinOp) and type(node.op) in allowed:
                return allowed[type(node.op)](evaluate(node.left), evaluate(node.right))
            if isinstance(node, ast.UnaryOp) and type(node.op) in allowed:
                return allowed[type(node.op)](evaluate(node.operand))
            raise ValueError("Unsupported expression")
        tree = ast.parse(expression, mode="eval")
        result = evaluate(tree)
        if isinstance(result, float) and result.is_integer():
            return int(result)
        return round(result, 6)

    @run_on_ui_thread
    def _initialize_tts(self):
        if not ANDROID or self._tts is not None:
            return
        try:
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            TextToSpeech = autoclass("android.speech.tts.TextToSpeech")
            self._tts_listener = RamuTTSInitListener(self)
            self._tts = TextToSpeech(PythonActivity.mActivity, self._tts_listener)
        except Exception:
            self._tts_available = False

    @run_on_ui_thread
    def _tts_ready(self, status):
        try:
            TextToSpeech = autoclass("android.speech.tts.TextToSpeech")
            self._tts_available = (int(status) == int(TextToSpeech.SUCCESS))
            if self._tts_available:
                self._tts.setSpeechRate(0.88)
                self._tts.setPitch(0.82)
                self.status = "VOICE ENGINE READY"
                if self._pending_speech:
                    pending = self._pending_speech
                    self._pending_speech = None
                    self.speak_reply(pending)
            else:
                self.status = "VOICE ENGINE INIT FAILED"
        except Exception as exc:
            self._tts_available = False
            self.status = "TTS INIT ERROR: " + str(exc)[:45]

    @run_on_ui_thread
    def speak_reply(self, reply):
        if not ANDROID:
            return
        if self._tts is None or not self._tts_available:
            self._pending_speech = reply
            self.status = "WAITING FOR VOICE ENGINE"
            return
        try:
            TextToSpeech = autoclass("android.speech.tts.TextToSpeech")
            JavaString = autoclass("java.lang.String")
            HashMap = autoclass("java.util.HashMap")
            speech_params = HashMap()
            # Use Android's legacy three-argument overload. Pyjnius resolves
            # this overload more reliably than the newer Bundle signature.
            result = self._tts.speak(
                JavaString(str(reply)),
                int(TextToSpeech.QUEUE_FLUSH),
                speech_params
            )
            if int(result) == int(TextToSpeech.ERROR):
                self.status = "VOICE OUTPUT ERROR"
            else:
                self.status = "RAMU SPEAKING"
        except Exception as exc:
            self.status = "SPEAK ERROR: " + str(exc)[:45]

    def toggle_wake_word(self):
        if self.wake_mode_enabled:
            self.disable_wake_word()
        else:
            self.enable_wake_word()

    def enable_wake_word(self):
        if not ANDROID:
            self.status = "WAKE WORD REQUIRES ANDROID"
            return
        self.wake_mode_enabled = True
        self.awaiting_command = False
        self.wake_button_text = "STOP WAKE WORD"
        self.status = "REQUESTING MICROPHONE PERMISSION..."
        self.system_state = "WAKE STANDBY"
        self.privacy_state = "MIC ACTIVE WHEN LISTENING"
        try:
            request_permissions([Permission.RECORD_AUDIO], self._on_wake_permissions_result)
        except Exception as exc:
            self.disable_wake_word()
            self.status = "PERMISSION ERROR: " + str(exc)[:55]

    def _on_wake_permissions_result(self, permissions, grants):
        if not self.wake_mode_enabled:
            return
        if not grants or not all(grants):
            Clock.schedule_once(lambda dt: self._wake_permission_denied(), 0)
            return
        Clock.schedule_once(lambda dt: self._start_custom_recognition(), 0.2)

    def _wake_permission_denied(self):
        self.disable_wake_word()
        self.status = "MICROPHONE PERMISSION REQUIRED"

    def disable_wake_word(self):
        self.wake_mode_enabled = False
        self.awaiting_command = False
        self.wake_button_text = "ENABLE WAKE WORD: RAMU"
        if self._wake_restart_event is not None:
            try:
                self._wake_restart_event.cancel()
            except Exception:
                pass
            self._wake_restart_event = None
        self._destroy_recognizer()
        self.status = "WAKE WORD OFF"
        self.system_state = "STANDBY"
        self.privacy_state = "LOCAL MODE"

    @run_on_ui_thread
    def _destroy_recognizer(self):
        recognizer = self._speech_recognizer
        self._speech_recognizer = None
        self._recognition_listener = None
        if recognizer is not None:
            try:
                recognizer.cancel()
            except Exception:
                pass
            try:
                recognizer.destroy()
            except Exception:
                pass

    def _schedule_wake_restart(self, delay=1.5):
        if not self.wake_mode_enabled:
            return
        if self._wake_restart_event is not None:
            try:
                self._wake_restart_event.cancel()
            except Exception:
                pass
        self._wake_restart_event = Clock.schedule_once(
            lambda dt: self._restart_wake_listening(), max(0.8, float(delay))
        )

    def _restart_wake_listening(self):
        self._wake_restart_event = None
        if self.wake_mode_enabled:
            self._start_custom_recognition()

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
        Clock.schedule_once(lambda dt: self._start_custom_recognition(), 0)

    def _set_status(self, value):
        self.status = value
        self.system_state = "STANDBY"

    def _voice_status(self, value):
        self.status = value
        self.system_state = "LISTENING"

    def _voice_error(self, error):
        # Android SpeechRecognizer error codes are reported without opening Google's UI.
        messages = {
            1: "NETWORK TIMEOUT", 2: "NETWORK ERROR", 3: "AUDIO ERROR",
            4: "SERVER ERROR", 5: "CLIENT ERROR", 6: "NO SPEECH DETECTED",
            7: "NO MATCH FOUND", 8: "RECOGNIZER BUSY", 9: "MICROPHONE PERMISSION ERROR"
        }
        self.status = messages.get(int(error), "VOICE RECOGNITION ERROR")
        if self.wake_mode_enabled:
            self.system_state = "WAKE STANDBY"
            self._schedule_wake_restart(2.5)
        else:
            self.system_state = "STANDBY"

    @run_on_ui_thread
    def _start_custom_recognition(self):
        try:
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            context = PythonActivity.mActivity
            SpeechRecognizer = autoclass("android.speech.SpeechRecognizer")
            Intent = autoclass("android.content.Intent")
            RecognizerIntent = autoclass("android.speech.RecognizerIntent")

            if not SpeechRecognizer.isRecognitionAvailable(context):
                self.status = "NO SPEECH SERVICE AVAILABLE"
                self.system_state = "STANDBY"
                return

            if self._speech_recognizer is not None:
                try:
                    self._speech_recognizer.destroy()
                except Exception:
                    pass

            self._speech_recognizer = SpeechRecognizer.createSpeechRecognizer(context)
            self._recognition_listener = RamuRecognitionListener(self)
            self._speech_recognizer.setRecognitionListener(self._recognition_listener)

            intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
            intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            intent.putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, True)
            intent.putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 3)
            # No fixed language is forced: the installed recognition service chooses its configured language.
            self.status = "RAMU VOICE ENGINE STARTING..."
            self.system_state = "LISTENING"
            self._speech_recognizer.startListening(intent)
        except Exception as exc:
            self.status = "VOICE ENGINE ERROR: " + str(exc)[:65]
            if self.wake_mode_enabled:
                self.system_state = "WAKE STANDBY"
                self._schedule_wake_restart(3.0)
            else:
                self.system_state = "STANDBY"

    def on_speech_result(self, phrase):
        phrase = (phrase or "").strip()

        if self.wake_mode_enabled:
            if not phrase:
                self.status = "RAMU STANDBY - SAY 'RAMU'"
                self.system_state = "WAKE STANDBY"
                self._schedule_wake_restart(1.2)
                return

            if not self.awaiting_command:
                match = re.search(r"\bramu\b|ರಾಮು", phrase, flags=re.IGNORECASE)
                if not match:
                    self.status = "RAMU STANDBY - SAY 'RAMU'"
                    self.system_state = "WAKE STANDBY"
                    self._schedule_wake_restart(1.0)
                    return

                command = (phrase[:match.start()] + " " + phrase[match.end():]).strip(" ,.!?").strip()
                self.chat_text += "\n\nWAKE WORD: " + phrase
                if not command:
                    self.awaiting_command = True
                    self.status = "RAMU ACTIVATED - SPEAK NOW"
                    self.system_state = "COMMAND LISTENING"
                    self._schedule_wake_restart(0.8)
                    return
                phrase = command
            else:
                self.awaiting_command = False

            self.chat_text += "\nYOU (VOICE): " + phrase
            reply = self.handle_offline_command(phrase)
            self.chat_text += "\nRAMU: " + reply
            self.ids.message.text = phrase
            self.status = "COMMAND COMPLETED"
            self.system_state = "RAMU RESPONDING"
            self.speak_reply(reply)
            self._schedule_wake_restart(1.8 + min(len(reply) / 13.0, 5.0))
            return

        if not phrase:
            self.status = "NO SPEECH RECOGNIZED"
            self.system_state = "STANDBY"
            return
        self.chat_text += "\n\nYOU (VOICE): " + phrase
        reply = self.handle_offline_command(phrase)
        self.chat_text += "\nRAMU: " + reply
        self.status = "COMMAND COMPLETED"
        self.system_state = "READY"
        self.ids.message.text = phrase
        self.speak_reply(reply)



class RamuV19App(App):
    def build(self):
        self.title = "RAMU AI - JARVIS MODE"
        Window.clearcolor = (0.008, 0.018, 0.045, 1)
        Window.softinput_mode = "below_target"
        Builder.load_string(KV)
        self.root_widget = RamuRoot()
        return self.root_widget

    @run_on_ui_thread
    def on_stop(self):
        try:
            self.root_widget.wake_mode_enabled = False
            if self.root_widget._wake_restart_event is not None:
                self.root_widget._wake_restart_event.cancel()
            if self.root_widget._speech_recognizer is not None:
                self.root_widget._speech_recognizer.destroy()
            if self.root_widget._tts is not None:
                self.root_widget._tts.stop()
                self.root_widget._tts.shutdown()
        except Exception:
            pass


if __name__ == "__main__":
    RamuV19App().run()
