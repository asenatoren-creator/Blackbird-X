import socket,ipaddress,concurrent.futures
PORTS=[22,53,80,443,445,554,631,8000,8080,8443,9100]

def _local_ip():
    s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
    try: s.connect(('192.0.2.1',80)); return s.getsockname()[0]
    finally: s.close()

def _probe(host):
    opened=[]
    for port in PORTS:
        try:
            with socket.create_connection((str(host),port),timeout=.15): opened.append(port)
        except OSError: pass
    return str(host),opened

def scan_private_network():
    try:
        ip=ipaddress.ip_address(_local_ip())
        if not ip.is_private: return 'Stopped: detected IP is not a private address.'
        net=ipaddress.ip_network(str(ip)+'/24',strict=False); hosts=list(net.hosts())[:254]; found=[]
        with concurrent.futures.ThreadPoolExecutor(max_workers=24) as pool:
            for host,ports in pool.map(_probe,hosts):
                if ports: found.append(f'{host}  TCP: {", ".join(map(str,ports))}')
        return 'Private subnet: '+str(net)+'\n'+('\n'.join(found) if found else 'No common open TCP ports detected.')+'\nInventory only; no authentication or exploitation.'
    except Exception as e: return 'Scan error: '+str(e)
