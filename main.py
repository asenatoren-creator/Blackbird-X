import threading
from datetime import datetime
from kivy.app import App
from kivy.lang import Builder
from kivy.clock import Clock, mainthread
from kivy.uix.boxlayout import BoxLayout
from kivy.properties import StringProperty
from core.audit import device_overview, root_status, read_logcat
from core.reports import save_report
from modules.network import scan_private_network
from modules.android_hw import hardware_overview, open_android_settings, get_gps_location, send_ir_code

KV = r'''
#:import dp kivy.metrics.dp
<BCButton@Button>:
    size_hint_y: None
    height: dp(46)
    background_normal: ''
    background_color: (0.08, 0.48, 0.38, 1)
    color: (0.92, 0.98, 0.96, 1)
    bold: True
<BCLabel@Label>:
    color: (0.83, 0.90, 0.92, 1)
    halign: 'left'
    valign: 'middle'
    text_size: self.size
<RootView>:
    orientation: 'vertical'
    padding: dp(14)
    spacing: dp(9)
    canvas.before:
        Color:
            rgba: (0.025, 0.035, 0.05, 1)
        Rectangle:
            pos: self.pos
            size: self.size
    BCLabel:
        text: '[b]BLACKCORE X[/b]  [color=55d6ad]MOBILE SECURITY LAB[/color]'
        markup: True
        font_size: '20sp'
        size_hint_y: None
        height: dp(38)
    BCLabel:
        text: 'ANDROID • LOCAL AUDIT • HARDWARE DIAGNOSTICS'
        font_size: '10sp'
        size_hint_y: None
        height: dp(20)
    ScrollView:
        do_scroll_x: False
        GridLayout:
            cols: 1
            spacing: dp(9)
            size_hint_y: None
            height: self.minimum_height
            BoxLayout:
                orientation: 'vertical'
                padding: dp(12)
                spacing: dp(8)
                size_hint_y: None
                height: dp(145)
                canvas.before:
                    Color:
                        rgba: (0.055, 0.075, 0.10, 1)
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [dp(12)]
                BCLabel:
                    text: '[b]SYSTEM STATUS[/b]'
                    markup: True
                    size_hint_y: None
                    height: dp(25)
                BCLabel:
                    text: root.status_text
                BCButton:
                    text: 'REFRESH DEVICE AUDIT'
                    on_release: root.refresh_status()
            BoxLayout:
                orientation: 'vertical'
                padding: dp(12)
                spacing: dp(8)
                size_hint_y: None
                height: dp(190)
                canvas.before:
                    Color:
                        rgba: (0.055, 0.075, 0.10, 1)
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [dp(12)]
                BCLabel:
                    text: '[b]NETWORK LAB[/b]'
                    markup: True
                    size_hint_y: None
                    height: dp(25)
                BCLabel:
                    text: 'Inventory of your private /24 LAN; common TCP ports only. No login or exploit attempts.'
                BCButton:
                    text: 'SCAN PRIVATE LOCAL NETWORK'
                    on_release: root.start_scan()
                BCLabel:
                    text: root.network_text
            BoxLayout:
                orientation: 'vertical'
                padding: dp(12)
                spacing: dp(7)
                size_hint_y: None
                height: dp(335)
                canvas.before:
                    Color:
                        rgba: (0.055, 0.075, 0.10, 1)
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [dp(12)]
                BCLabel:
                    text: '[b]HARDWARE LAB[/b]'
                    markup: True
                    size_hint_y: None
                    height: dp(25)
                BCLabel:
                    text: root.hardware_text
                BCButton:
                    text: 'OPEN BLUETOOTH SETTINGS'
                    on_release: root.open_settings('bluetooth')
                BCButton:
                    text: 'OPEN NFC SETTINGS'
                    on_release: root.open_settings('nfc')
                BCButton:
                    text: 'OPEN WI-FI SETTINGS'
                    on_release: root.open_settings('wifi')
                BCButton:
                    text: 'REQUEST GPS LOCATION'
                    on_release: root.gps()
                BCLabel:
                    text: root.gps_text
            BoxLayout:
                orientation: 'vertical'
                padding: dp(12)
                spacing: dp(7)
                size_hint_y: None
                height: dp(170)
                canvas.before:
                    Color:
                        rgba: (0.055, 0.075, 0.10, 1)
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [dp(12)]
                BCLabel:
                    text: '[b]ROOT & SYSTEM LOGS[/b]'
                    markup: True
                    size_hint_y: None
                    height: dp(25)
                BCButton:
                    text: 'CHECK ROOT STATUS'
                    on_release: root.check_root()
                BCButton:
                    text: 'READ RECENT SYSTEM LOGS'
                    on_release: root.logs()
                BCLabel:
                    text: root.root_text
            BoxLayout:
                orientation: 'vertical'
                padding: dp(12)
                spacing: dp(7)
                size_hint_y: None
                height: dp(150)
                canvas.before:
                    Color:
                        rgba: (0.055, 0.075, 0.10, 1)
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [dp(12)]
                BCLabel:
                    text: '[b]INFRARED / REPORTS[/b]'
                    markup: True
                    size_hint_y: None
                    height: dp(25)
                BCButton:
                    text: 'SEND SHORT TEST IR PULSE'
                    on_release: root.ir_test()
                BCButton:
                    text: 'EXPORT JSON SECURITY REPORT'
                    on_release: root.export_report()
    BCLabel:
        text: root.footer_text
        font_size: '10sp'
        size_hint_y: None
        height: dp(22)
'''


class RootView(BoxLayout):
    status_text = StringProperty('Loading…')
    hardware_text = StringProperty('Checking hardware…')
    network_text = StringProperty('No scan started.')
    root_text = StringProperty('Root status not checked.')
    gps_text = StringProperty('GPS not requested.')
    footer_text = StringProperty('Only test devices and networks you own or are authorized to assess.')
    last_network = 'Not scanned'

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        Clock.schedule_once(lambda *_: self.refresh_status(), .4)

    def refresh_status(self):
        self.status_text = device_overview()
        self.hardware_text = hardware_overview()

    def start_scan(self):
        self.network_text = 'Scanning private subnet…'
        def work():
            result = scan_private_network()
            self.last_network = result
            Clock.schedule_once(lambda dt: setattr(self, 'network_text', result), 0)
        threading.Thread(target=work, daemon=True).start()

    def open_settings(self, name):
        self.footer_text = open_android_settings(name)

    def gps(self):
        self.gps_text = 'Requesting GPS provider…'
        def on_location(**kw):
            self._show_gps(kw)
        def on_status(**kw):
            self._show_gps_status(kw)
        self.footer_text = get_gps_location(on_location=on_location, on_status=on_status)

    @mainthread
    def _show_gps(self, kw):
        lat = kw.get('lat')
        lon = kw.get('lon')
        if lat is not None and lon is not None:
            self.gps_text = 'GPS: %.6f, %.6f' % (lat, lon)
        else:
            self.gps_text = 'GPS update: ' + str(kw)

    @mainthread
    def _show_gps_status(self, kw):
        self.gps_text = 'GPS status: ' + str(kw.get('status', kw))

    def check_root(self):
        self.root_text = root_status()

    def logs(self):
        self.root_text = read_logcat()

    def ir_test(self):
        self.footer_text = send_ir_code(38000, [900, 450])

    def export_report(self):
        report = {
            'application': 'BLACKCORE X',
            'created': datetime.now().isoformat(),
            'device': self.status_text,
            'hardware': self.hardware_text,
            'gps': self.gps_text,
            'root': self.root_text,
            'network': self.last_network,
        }
        self.footer_text = 'Saved: ' + save_report(report)


class BlackcoreApp(App):
    def build(self):
        Builder.load_string(KV)
        return RootView()


if __name__ == '__main__':
    BlackcoreApp().run()
