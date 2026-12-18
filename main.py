__version__ = "9.0.0"

from kivy.app import App
from kivy.lang import Builder
from kivy.properties import StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.core.window import Window
from kivy.clock import Clock

ANDROID = False
try:
    from android.permissions import request_permissions, Permission
    from jnius import autoclass, PythonJavaClass, java_method
    ANDROID = True
except Exception:
    request_permissions = None
    Permission = None
    autoclass = None
    PythonJavaClass = object
    java_method = lambda *args, **kwargs: (lambda fn: fn)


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
        text: "PERSONAL ASSISTANT | V9"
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
            text: "🎙 SPEAK"
            on_release: root.start_voice_input()
    Label:
        text: "Speak Kannada or English. Automatic detection depends on your Android speech service."
        font_size: "10sp"
        color: 0.45, 0.65, 0.78, 1
        size_hint_y: None
        height: "42dp"
"""


if ANDROID:
    class RamuRecognitionListener(PythonJavaClass):
        __javainterfaces__ = ["android/speech/RecognitionListener"]
        __javacontext__ = "app"

        def __init__(self, root):
            super().__init__()
            self.root = root

        @java_method("(Landroid/os/Bundle;)V")
        def onReadyForSpeech(self, params):
            Clock.schedule_once(lambda dt: setattr(self.root, "status", "LISTENING — SPEAK NOW"), 0)

        @java_method("()V")
        def onBeginningOfSpeech(self):
            pass

        @java_method("(F)V")
        def onRmsChanged(self, rmsdB):
            pass

        @java_method("([B)V")
        def onBufferReceived(self, buffer):
            pass

        @java_method("()V")
        def onEndOfSpeech(self):
            Clock.schedule_once(lambda dt: setattr(self.root, "status", "PROCESSING SPEECH..."), 0)

        @java_method("(I)V")
        def onError(self, error):
            messages = {
                1: "Network timeout. Try again.",
                2: "Network error. Check internet.",
                3: "Audio recording error.",
                5: "No speech detected. Try again.",
                6: "Speech ended. Try again.",
                7: "Could not understand. Speak clearly.",
                8: "Speech service busy. Retry shortly.",
                9: "Microphone permission missing.",
                12: "Language not supported by this service.",
                13: "Language download required by this service.",
            }
            msg = messages.get(int(error), "Speech recognition failed. Tap SPEAK to retry.")
            Clock.schedule_once(lambda dt: setattr(self.root, "status", msg), 0)

        @java_method("(Landroid/os/Bundle;)V")
        def onResults(self, results):
            try:
                sr = autoclass("android.speech.SpeechRecognizer")
                matches = results.getStringArrayList(sr.RESULTS_RECOGNITION)
                phrase = str(matches.get(0)) if matches and matches.size() else ""
                Clock.schedule_once(lambda dt: self.root.on_speech_result(phrase), 0)
            except Exception as exc:
                msg = str(exc)
                Clock.schedule_once(lambda dt: setattr(self.root, "status", "Speech result error: " + msg[:80]), 0)

        @java_method("(Landroid/os/Bundle;)V")
        def onPartialResults(self, partialResults):
            pass

        @java_method("(ILandroid/os/Bundle;)V")
        def onEvent(self, eventType, params):
            pass


class RamuRoot(BoxLayout):
    status = StringProperty("SYSTEM READY")
    chat_text = StringProperty(
        "RAMU: Hello! I am Ramu V9.\\n"
        "RAMU: Tap SPEAK and talk in Kannada or English.\\n"
        "RAMU: Android automatic language detection is requested where supported."
    )

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.speech_recognizer = None
        self.speech_listener = None
        self.speech_intent = None

    def send_text(self, message):
        message = (message or "").strip()
        if message:
            self.chat_text += "\\n\\nYOU: " + message
            self.chat_text += "\\nRAMU: Message received. AI answers will be added next."
            self.status = "MESSAGE RECEIVED"

    def start_voice_input(self):
        if not ANDROID:
            self.status = "Voice recognition is available in the Android APK."
            return
        try:
            self.status = "CHECKING MICROPHONE PERMISSION..."
            request_permissions([Permission.RECORD_AUDIO], self._on_permissions_result)
        except Exception as exc:
            self.status = "Permission error: " + str(exc)[:90]

    def _on_permissions_result(self, permissions, grants):
        if not grants or not all(grants):
            Clock.schedule_once(lambda dt: setattr(self, "status", "Microphone permission denied. Enable it in Android Settings."), 0)
            return
        Clock.schedule_once(lambda dt: self._begin_android_recognition(), 0)

    def _begin_android_recognition(self):
        try:
            activity = autoclass("org.kivy.android.PythonActivity").mActivity
            sr = autoclass("android.speech.SpeechRecognizer")
            ri = autoclass("android.speech.RecognizerIntent")
            Intent = autoclass("android.content.Intent")

            if not sr.isRecognitionAvailable(activity):
                self.status = "No Android speech recognition service is available."
                return

            if self.speech_recognizer is None:
                self.speech_recognizer = sr.createSpeechRecognizer(activity)
                self.speech_listener = RamuRecognitionListener(self)
                self.speech_recognizer.setRecognitionListener(self.speech_listener)

            intent = Intent(ri.ACTION_RECOGNIZE_SPEECH)
            intent.putExtra(ri.EXTRA_LANGUAGE_MODEL, ri.LANGUAGE_MODEL_FREE_FORM)
            intent.putExtra(ri.EXTRA_PARTIAL_RESULTS, False)

            # Android 14+ speech services may support automatic language detection.
            intent.putExtra("android.speech.extra.ENABLE_LANGUAGE_DETECTION", True)
            intent.putExtra("android.speech.extra.ENABLE_LANGUAGE_SWITCHING", True)

            # Do not force a single locale; let the speech service choose when supported.
            self.speech_intent = intent
            self.status = "STARTING MICROPHONE..."
            self.speech_recognizer.startListening(self.speech_intent)
        except Exception as exc:
            self.status = "Could not start speech: " + str(exc)[:100]

    def on_speech_result(self, phrase):
        phrase = (phrase or "").strip()
        if not phrase:
            self.status = "No speech recognized. Tap SPEAK to retry."
            return
        self.chat_text += "\\n\\nYOU (VOICE): " + phrase
        self.chat_text += "\\nRAMU: I recognized your speech. AI replies and spoken responses come next."
        self.status = "SPEECH RECOGNIZED"
        try:
            self.ids.message.text = phrase
        except Exception:
            pass

    def on_stop(self):
        try:
            if self.speech_recognizer is not None:
                self.speech_recognizer.destroy()
                self.speech_recognizer = None
                self.speech_listener = None
        except Exception:
            pass


class RamuV9App(App):
    def build(self):
        self.title = "RAMU AI - PERSONAL ASSISTANT"
        Window.clearcolor = (0.025, 0.045, 0.10, 1)
        try:
            Window.softinput_mode = "below_target"
        except Exception:
            pass
        Builder.load_string(KV)
        return RamuRoot()


if __name__ == "__main__":
    RamuV9App().run()
