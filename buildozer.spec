
[app]
p4a.branch = develop
title = RAMU AI
package.name = ramuai
package.domain = com.ramuassistant
source.dir = .
source.include_exts = py,kv,png,jpg,atlas,txt
version = 8.0.0

requirements = python3,kivy,pyjnius,charset-normalizer==2.1.1

orientation = portrait
fullscreen = 0

android.permissions = INTERNET,RECORD_AUDIO,MODIFY_AUDIO_SETTINGS
android.api = 35
android.minapi = 24
android.build_tools_version = 35.0.0
android.archs = arm64-v8a
android.allow_backup = True
android.skip_update = True

android.sdk_path = /usr/local/lib/android/sdk
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 0
