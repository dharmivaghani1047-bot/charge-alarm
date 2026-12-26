[app]
title = Charge Alarm
package.name = chargealarm
package.domain = org.example
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 0.1
requirements = python3,kivy,pyjnius
orientation = portrait
fullscreen = 0
android.permissions = WAKE_LOCK,VIBRATE,POST_NOTIFICATIONS
android.api = 34
android.minapi = 24
android.accept_sdk_license = True
p4a.branch = master

[buildozer]
log_level = 2
warn_on_root = 1
