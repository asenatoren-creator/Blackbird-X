[app]
title = ZETA GRAPH OSINT X2
package.name = zetagraphosintx2
package.domain = org.zeta
source.dir = .
source.include_exts = py,kv,png,jpg,json,txt
version = 2.0.0
requirements = python3,kivy==2.3.1,requests,phonenumbers,dnspython,charset_normalizer==3.3.2
orientation = portrait
fullscreen = 0
android.permissions = INTERNET,ACCESS_NETWORK_STATE
android.api = 35
android.minapi = 24
android.archs = arm64-v8a
android.ndk = 27c
android.accept_sdk_license = True
android.enable_androidx = True
p4a.bootstrap = sdl2

[buildozer]
log_level = 2
warn_on_root = 1
