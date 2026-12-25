import re, socket
from urllib.parse import quote_plus
import requests
UA={'User-Agent':'ZETA-GRAPH-OSINT-X2/2.0 (public-source research)'}
TIMEOUT=12
SEARCH_ENGINES={'DuckDuckGo':'https://duckduckgo.com/?q=','Google':'https://www.google.com/search?q=','Bing':'https://www.bing.com/search?q=','Yandex':'https://yandex.com/search/?text='}

def public_search(q):
    links='\n'.join(f'{name}: {base}{quote_plus(q)}' for name,base in SEARCH_ENGINES.items())
    return {'text':'Поисковые запросы сформированы. Откройте поисковую систему для просмотра результатов.\n'+links,'url':SEARCH_ENGINES['DuckDuckGo']+quote_plus(q)}

def public_registry_links(q=''):
    term=quote_plus(q)
    return [
      {'title':'ФНС России — ЕГРЮЛ / ЕГРИП','text':'Официальные открытые сведения о юридических лицах и ИП. Поиск по организациям, не закрытым персональным досье.','url':'https://egrul.nalog.ru/'},
      {'title':'ФНС России — проверка контрагента','text':'Официальный сервис проверки сведений о контрагенте.','url':'https://pb.nalog.ru/'},
      {'title':'МВД России — официальный портал','text':'Публичные сообщения, нормативные документы и открытая информация МВД.','url':'https://мвд.рф/'},
      {'title':'ГИБДД — официальный портал','text':'Публичные сервисы и открытые сведения Госавтоинспекции. Не выполняет поиск владельца автомобиля по номеру.','url':'https://гибдд.рф/'},
      {'title':'ГАС Правосудие','text':'Публичная информация о судебных делах и судебных актах.','url':'https://sudrf.ru/'},
      {'title':'Федресурс','text':'Публичные сообщения о существенных фактах и юридических событиях.','url':'https://fedresurs.ru/'},
      {'title':'ЕИС Закупки','text':'Открытые сведения о государственных и муниципальных закупках.','url':'https://zakupki.gov.ru/'}]

def phone_lookup(q):
    try:
        import phonenumbers
        n=phonenumbers.parse(q,'RU')
        if not phonenumbers.is_possible_number(n): return {'text':'Номер не прошёл базовую проверку формата.'}
        from phonenumbers import geocoder, carrier
        return {'text':f'Формат: {phonenumbers.format_number(n, phonenumbers.PhoneNumberFormat.INTERNATIONAL)}\nРегиональная подсказка: {geocoder.description_for_number(n,"ru") or "не определена"}\nОператорская подсказка: {carrier.name_for_number(n,"ru") or "не определён"}\nЭто справочная информация, не данные владельца.'}
    except Exception as e: return {'text':f'Не удалось разобрать номер: {e}'}

def email_lookup(q):
    ok=bool(re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+",q))
    domain=q.rsplit('@',1)[-1] if ok else ''
    return {'text':f'Синтаксис: {"корректный" if ok else "некорректный"}\nДомен: {domain}\nПроверка не раскрывает владельца почты.'}

def domain_lookup(q):
    host=q.strip().lower().replace('https://','').replace('http://','').split('/')[0]
    lines=[]
    try:
        for item in socket.getaddrinfo(host,None):
            ip=item[4][0]
            if ip not in lines: lines.append(ip)
    except Exception as e: return {'text':f'DNS-запрос не выполнен: {e}'}
    result='\n'.join(lines) if lines else 'IP-адреса не найдены.'
    try:
        r=requests.get('https://rdap.org/domain/'+host,headers=UA,timeout=TIMEOUT)
        if r.ok:
            data=r.json(); result+='\nRDAP: '+str(data.get('ldhName',host))+'\nСтатус: '+', '.join(data.get('status',[]))
    except Exception: pass
    return {'text':f'Домен: {host}\n{result}'}

def username_lookup(q):
    sites={'GitHub':'https://github.com/','GitLab':'https://gitlab.com/','Reddit':'https://www.reddit.com/user/','Hacker News':'https://news.ycombinator.com/user?id=','Keybase':'https://keybase.io/'}
    return {'text':'Ссылки на публичные профили (совпадение имени не подтверждает личность):\n'+'\n'.join(f'{k}: {v+quote_plus(q)}' for k,v in sites.items()),'url':'https://github.com/'+quote_plus(q)}

def breach_check(email):
    # No leaked-database scraping. HIBP API requires the user's own API key; never send passwords.
    return {'text':'Автоматический запрос к HIBP не выполнен: для API нужен личный ключ пользователя. Откройте официальный сервис и проверяйте только собственный адрес.','url':'https://haveibeenpwned.com/'}

# --- Встроенный OSINT Toolbox (renkagod/osint-toolbox-mcp v1.1.1, MIT) ---
# Встроенные (без внешних программ) инструменты пакета: WHOIS/RDAP, DNS-over-HTTPS,
# поиск по crt.sh (certificate transparency) и снимки Wayback Machine.
try:
    from osint_toolbox_mcp import lookups as _tb_lookups
except Exception:
    _tb_lookups = None

def _toolbox_call(label, fn, arguments):
    if _tb_lookups is None or fn is None:
        return {'text': f'{label}: встроенный OSINT Toolbox недоступен в этой сборке.'}
    try:
        import asyncio
        return {'text': asyncio.run(fn(arguments))}
    except Exception as e:
        return {'text': f'{label}: не выполнено ({e})'}

def _is_ip(q):
    import ipaddress
    try:
        ipaddress.ip_address(q.strip())
        return True
    except Exception:
        return False

def toolbox_dns(q):
    return _toolbox_call('DNS (OSINT Toolbox)', getattr(_tb_lookups, 'dns_lookup', None), {'name': q.strip()})

def toolbox_whois(q):
    return _toolbox_call('WHOIS/RDAP (OSINT Toolbox)', getattr(_tb_lookups, 'whois_lookup', None), {'query': q.strip()})

def toolbox_crtsh(q):
    host = q.strip().lower().split('/')[0]
    if _is_ip(host):
        return {'text': 'crt.sh: применим только к доменным именам, не к IP-адресам.'}
    return _toolbox_call('crt.sh (OSINT Toolbox)', getattr(_tb_lookups, 'crtsh_certificate_search', None), {'domain': host})

def toolbox_wayback(q):
    return _toolbox_call('Wayback Machine (OSINT Toolbox)', getattr(_tb_lookups, 'wayback_snapshots', None), {'url': q.strip(), 'match': 'domain', 'limit': 20})
