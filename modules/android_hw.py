def _jnius():
    try:
        from jnius import autoclass
        return autoclass
    except Exception: return None

def hardware_overview():
    ac=_jnius()
    if not ac: return 'Android hardware bridge unavailable (desktop preview).'
    try:
        activity=ac('org.kivy.android.PythonActivity').mActivity; pm=activity.getPackageManager()
        features={'NFC':'android.hardware.nfc','Bluetooth':'android.hardware.bluetooth','Bluetooth LE':'android.hardware.bluetooth_le','Wi-Fi':'android.hardware.wifi','GPS':'android.hardware.location.gps','USB host':'android.hardware.usb.host','Consumer IR':'android.hardware.consumerir'}
        return '\n'.join(k+': '+('available' if pm.hasSystemFeature(v) else 'not reported') for k,v in features.items())
    except Exception as e: return 'Hardware query failed: '+str(e)

def open_android_settings(kind):
    ac=_jnius()
    if not ac: return 'Android settings intents require Android.'
    activity=ac('org.kivy.android.PythonActivity').mActivity; Intent=ac('android.content.Intent')
    actions={'bluetooth':'android.settings.BLUETOOTH_SETTINGS','nfc':'android.settings.NFC_SETTINGS','wifi':'android.settings.WIFI_SETTINGS'}
    activity.startActivity(Intent(actions.get(kind,'android.settings.SETTINGS')))
    return 'Opened Android '+kind+' settings.'

def get_gps_location(on_location=None, on_status=None):
    try:
        from plyer import gps
        gps.configure(on_location=on_location or (lambda **kw: None),
                      on_status=on_status or (lambda *a, **kw: None))
        gps.start(minTime=1000, minDistance=1)
        return 'GPS provider requested. Grant Android location permission; coordinates are not uploaded.'
    except Exception as e: return 'GPS unavailable: '+str(e)

def send_ir_code(freq,pattern):
    ac=_jnius()
    if not ac: return 'IR requires Android and compatible hardware.'
    try:
        activity=ac('org.kivy.android.PythonActivity').mActivity; mgr=activity.getSystemService('consumer_ir')
        if mgr is None or not mgr.hasIrEmitter(): return 'No built-in consumer IR emitter detected.'
        arr=ac('int[]')(pattern); mgr.transmit(int(freq),arr)
        return 'Sent short test pulse through built-in IR emitter.'
    except Exception as e: return 'IR unavailable: '+str(e)
