[app]
title = Babyfoot Arena
package.name = babyfootarena
package.domain = com.ademgames
source.dir = .
source.include_exts = py,png,jpg,jpeg,wav,ogg
version = 1.0
requirements = python3,pygame,pyjnius
orientation = portrait
fullscreen = 1
android.api = 35
android.minapi = 23
android.ndk = 25b
android.archs = arm64-v8a,armeabi-v7a
android.permissions = VIBRATE
p4a.bootstrap = sdl2
p4a.branch = develop

[buildozer]
log_level = 2
warn_on_root = 1
