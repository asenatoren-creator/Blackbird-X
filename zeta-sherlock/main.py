from kivy.app import App
from kivy.lang import Builder
from kivy.clock import Clock
from kivy.utils import platform
from kivy.core.clipboard import Clipboard
from kivy.uix.popup import Popup
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.metrics import dp
from concurrent.futures import ThreadPoolExecutor
from zeta_graph.engine import Investigation
from zeta_graph.sources import public_search, phone_lookup, email_lookup, domain_lookup, username_lookup, public_registry_links, breach_check, toolbox_dns, toolbox_whois, toolbox_crtsh, toolbox_wayback
from zeta_graph.report import export_sherlock_style_report

KV = r'''
#:import dp kivy.metrics.dp
BoxLayout:
    orientation: 'vertical'
    canvas.before:
        Color:
            rgba: .025, .035, .06, 1
        Rectangle:
            pos: self.pos
            size: self.size
    BoxLayout:
        size_hint_y: None
        height: dp(58)
        padding: dp(14), 0
        canvas.before:
            Color:
                rgba: .045, .075, .12, 1
            Rectangle:
                pos: self.pos
                size: self.size
        Label:
            text: '[b]ZETA GRAPH OSINT[/b]  [color=45B7FF]X2[/color]'
            markup: True
            font_size: '19sp'
            halign: 'left'
            valign: 'middle'
            text_size: self.size
    TextInput:
        id: query
        size_hint_y: None
        height: dp(76)
        hint_text: 'Телефон, email, ник, IP, домен, VIN или поисковый запрос'
        multiline: False
        padding: dp(12), dp(12)
        background_color: .075, .11, .17, 1
        foreground_color: .94, .97, 1, 1
        hint_text_color: .48, .57, .68, 1
        cursor_color: .25, .72, 1, 1
    BoxLayout:
        size_hint_y: None
        height: dp(48)
        padding: dp(8), dp(4)
        spacing: dp(6)
        Button:
            text: 'ИСКАТЬ'
            background_normal: ''
            background_color: .05, .43, .78, 1
            on_release: app.start_query()
        Button:
            text: 'РЕЕСТРЫ'
            background_normal: ''
            background_color: .12, .23, .36, 1
            on_release: app.show_registries()
        Button:
            text: 'УТЕЧКИ'
            background_normal: ''
            background_color: .12, .23, .36, 1
            on_release: app.show_breach_help()
    BoxLayout:
        size_hint_y: None
        height: dp(38)
        padding: dp(10), 0
        Label:
            id: status
            text: 'Готов к поиску по открытым источникам'
            color: .55, .75, .9, 1
            font_size: '12sp'
            halign: 'left'
            valign: 'middle'
            text_size: self.size
    BoxLayout:
        size_hint_y: None
        height: dp(44)
        padding: dp(8), dp(3)
        Button:
            text: 'OSINT TOOLBOX: СТАТУС И КАТАЛОГ'
            background_normal: ''
            background_color: .10, .30, .22, 1
            on_release: app.show_toolbox()
    ScrollView:
        do_scroll_x: False
        BoxLayout:
            id: results
            orientation: 'vertical'
            size_hint_y: None
            height: self.minimum_height
            padding: dp(10)
            spacing: dp(8)
    BoxLayout:
        size_hint_y: None
        height: dp(48)
        padding: dp(8), dp(4)
        Button:
            text: 'ЭКСПОРТ JSON'
            background_normal: ''
            background_color: .10, .25, .35, 1
            on_release: app.export_json()
        Button:
            text: 'ОТЧЁТ SHERLOCK'
            background_normal: ''
            background_color: .05, .36, .48, 1
            on_release: app.export_sherlock_report()
        Button:
            text: 'ОЧИСТИТЬ'
            background_normal: ''
            background_color: .30, .12, .16, 1
            on_release: app.clear_results()
'''

class ZetaApp(App):
    title = 'ZETA GRAPH OSINT X2'
    def build(self):
        self.investigation = Investigation()
        self.pool = ThreadPoolExecutor(max_workers=5)
        self.report_items = []
        self.last_query = ''
        self.root = Builder.load_string(KV)
        return self.root

    def add_result(self, title, body, url=None):
        self.report_items.append({'title': str(title), 'text': str(body), 'url': str(url) if url else ''})
        box = BoxLayout(orientation='vertical', size_hint_y=None, padding=dp(10), spacing=dp(4))
        box.bind(minimum_height=box.setter('height'))
        box.canvas.before.clear()
        with box.canvas.before:
            from kivy.graphics import Color, RoundedRectangle
            Color(.055, .085, .13, 1)
            box.bg = RoundedRectangle(pos=box.pos, size=box.size, radius=[dp(8)])
        box.bind(pos=lambda w, p: setattr(w.bg, 'pos', p), size=lambda w, s: setattr(w.bg, 'size', s))
        heading = Label(text=f'[b]{title}[/b]', markup=True, size_hint_y=None, height=dp(26), color=(.35,.75,1,1), halign='left', valign='middle', text_size=(self.root.width-dp(48),None))
        text = Label(text=str(body), size_hint_y=None, halign='left', valign='top', color=(.88,.92,.97,1), font_size='13sp', text_size=(self.root.width-dp(48),None))
        text.bind(texture_size=lambda w,s: setattr(w,'height',s[1]+dp(8)))
        box.add_widget(heading); box.add_widget(text)
        if url:
            btn=Button(text='Открыть источник', size_hint_y=None, height=dp(36), background_normal='', background_color=(.08,.32,.52,1))
            btn.bind(on_release=lambda *_: self.open_url(url)); box.add_widget(btn)
        self.root.ids.results.add_widget(box)

    def open_url(self, url):
        try:
            from kivy.utils import platform
            if platform == 'android':
                from jnius import autoclass
                Intent=autoclass('android.content.Intent'); Uri=autoclass('android.net.Uri')
                PythonActivity=autoclass('org.kivy.android.PythonActivity')
                intent=Intent(Intent.ACTION_VIEW, Uri.parse(url)); PythonActivity.mActivity.startActivity(intent)
            else:
                import webbrowser; webbrowser.open(url)
        except Exception as e: self.set_status(f'Не удалось открыть ссылку: {e}')

    def set_status(self, value): self.root.ids.status.text = value
    def start_query(self):
        q=self.root.ids.query.text.strip()
        if not q: self.set_status('Введите запрос'); return
        self.root.ids.results.clear_widgets(); self.report_items = []; self.last_query = q; self.set_status('Выполняется поиск…')
        self.investigation.run_query(q)
        self.pool.submit(self._worker, q)

    def _worker(self, q):
        jobs=[('Публичный веб-поиск', lambda: public_search(q)), ('Государственные открытые источники', lambda: public_registry_links(q))]
        if '@' in q and '.' in q: jobs += [('Проверка email', lambda: email_lookup(q)), ('Проверка известных утечек', lambda: breach_check(q))]
        elif q.replace('+','').replace(' ','').replace('-','').isdigit(): jobs += [('Телефон', lambda: phone_lookup(q))]
        elif q.startswith('@'): jobs += [('Поиск никнейма', lambda: username_lookup(q.lstrip('@')))]
        elif '.' in q and ' ' not in q: jobs += [('Домен / IP', lambda: domain_lookup(q)), ('DNS-записи (OSINT Toolbox)', lambda: toolbox_dns(q)), ('WHOIS / RDAP (OSINT Toolbox)', lambda: toolbox_whois(q)), ('crt.sh: поддомены (OSINT Toolbox)', lambda: toolbox_crtsh(q)), ('Wayback: снимки (OSINT Toolbox)', lambda: toolbox_wayback(q))]
        for title, fn in jobs:
            try:
                result=fn()
                Clock.schedule_once(lambda dt,t=title,r=result: self.add_result(t, r.get('text','Нет данных'), r.get('url')))
            except Exception as e:
                Clock.schedule_once(lambda dt,t=title,err=str(e): self.add_result(t, f'Ошибка: {err}'))
        Clock.schedule_once(lambda dt: self.set_status('Поиск завершён. Проверяйте источники и дату данных.'))

    def show_registries(self):
        self.root.ids.results.clear_widgets(); self.report_items = []; self.last_query = 'Каталог официальных открытых реестров'
        for item in public_registry_links(''):
            self.add_result(item['title'], item['text'], item.get('url'))
        self.set_status('Официальные публичные порталы; закрытые ведомственные базы не подключаются.')

    def show_toolbox(self):
        self.root.ids.results.clear_widgets(); self.report_items = []; self.last_query = 'OSINT Toolbox — статус и каталог инструментов'
        try:
            from osint_toolbox_mcp.tools import TOOLS
            builtin = [t for t in TOOLS if t.requires is None]
            external = [t for t in TOOLS if t.requires is not None]
            self.add_result('OSINT Toolbox (osint-toolbox-mcp v1.1.1, MIT)', f'Встроено инструментов: {len(TOOLS)}. Работают прямо в приложении (без внешних программ): {len(builtin)} (WHOIS/RDAP, DNS, crt.sh, Wayback, статус). Внешних CLI-программ в каталоге: {len(external)} — на Android их бинарников нет, поэтому они показаны справочно с командами установки для ПК.')
            for tool in TOOLS:
                kind = 'встроенный, работает в приложении' if tool.requires is None else 'внешняя программа (для ПК, на Android недоступна)'
                body = f'{tool.description}\nТип: {kind}.'
                if tool.install: body += f'\nУстановка на ПК: {tool.install}'
                self.add_result(f'{tool.label} — {tool.title}', body)
        except Exception as e:
            self.add_result('OSINT Toolbox', f'Не удалось загрузить каталог: {e}')
        self.set_status('Каталог OSINT Toolbox: встроенные инструменты работают в приложении, внешние показаны справочно.')

    def show_breach_help(self):
        self.root.ids.results.clear_widgets(); self.report_items = []; self.last_query = 'Справка по легальной проверке утечек'
        self.add_result('Проверка утечек', 'Проверяются только легальные сервисы уведомления об утечках. Для Have I Been Pwned нужен ваш API-ключ. Не загружайте пароли и чужие персональные данные.')
        self.add_result('Have I Been Pwned', 'Официальный сервис проверки адресов электронной почты на известных инцидентах.', 'https://haveibeenpwned.com/')
        self.add_result('Совет', 'Проверяйте только свои адреса и домены, которыми вы владеете или уполномочены управлять.')

    def export_sherlock_report(self):
        try:
            if not self.report_items:
                self.set_status('Сначала выполни поиск или открой раздел реестров')
                return
            paths = export_sherlock_style_report(self.last_query or 'Без названия', self.report_items)
            self.set_status('Отчёт сформирован: ' + paths['html'])
            self.add_result('Отчёт Sherlock-style готов', 'Созданы HTML-отчёт и JSON-данные. В отчёт включены только результаты, уже полученные приложением из открытых источников. Это не прямое подключение к серверам Sherlock Report.')
        except Exception as e:
            self.set_status(f'Ошибка формирования отчёта: {e}')

    def export_json(self):
        try:
            path=self.investigation.export_folder()
            self.set_status(f'Экспорт сохранён: {path}')
        except Exception as e: self.set_status(f'Ошибка экспорта: {e}')
    def clear_results(self): self.root.ids.results.clear_widgets(); self.root.ids.query.text=''; self.report_items=[]; self.last_query=''; self.set_status('Очищено')
    def on_stop(self): self.pool.shutdown(wait=False)

if __name__ == '__main__': ZetaApp().run()
