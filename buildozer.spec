[app]
title = RAMU AI
package.name = ramuai
package.domain = com.ramuassistant
source.dir = .
source.include_exts = py,kv,png,jpg,atlas,txt
version = 8.0.0
requirements = python3,kivy,pyjnius
orientation = portrait
fullscreen = 0
android.permissions = INTERNET,RECORD_AUDIO,MODIFY_AUDIO_SETTINGS
android.api = 35
android.minapi = 23
android.build_tools_version = 35.0.0
android.archs = arm64-v8a
android.allow_backup = True
android.skip_update = False

[buildozer]
log_level = 2
warn_on_root = 0
