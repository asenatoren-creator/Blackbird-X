[app]
title = BLACKCORE X
package.name = blackcorex
package.domain = org.blackcore
source.dir = .
source.include_exts = py,kv,png,jpg,json,txt,md
version = 1.0.0
requirements = python3,kivy==2.3.1,pyjnius,plyer,charset_normalizer==3.3.2
orientation = portrait
fullscreen = 0
android.api = 35
android.minapi = 24
android.build_tools = 35.0.0
android.ndk = 27c
android.archs = arm64-v8a
android.accept_sdk_license = True
android.permissions = INTERNET,ACCESS_NETWORK_STATE,ACCESS_WIFI_STATE,ACCESS_COARSE_LOCATION,ACCESS_FINE_LOCATION,BLUETOOTH,BLUETOOTH_ADMIN,BLUETOOTH_SCAN,BLUETOOTH_CONNECT,NFC,TRANSMIT_IR
android.features = android.hardware.nfc:optional,android.hardware.bluetooth:optional,android.hardware.wifi:optional,android.hardware.consumerir:optional,android.hardware.usb.host:optional
android.enable_androidx = True
p4a.bootstrap = sdl2

[buildozer]
log_level = 2
warn_on_root = 1
