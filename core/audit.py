import os, platform, subprocess

def device_overview():
    return '\n'.join(['Platform: '+platform.platform(),'Python: '+platform.python_version(),'Android system: '+('detected' if os.path.exists('/system/build.prop') else 'not detected'),'Home: '+os.path.expanduser('~')])

def root_status():
    paths=['/system/bin/su','/system/xbin/su','/sbin/su','/su/bin/su']
    found=[p for p in paths if os.path.exists(p)]
    try:
        r=subprocess.run(['which','su'],capture_output=True,text=True,timeout=3)
        if r.stdout.strip(): found.append(r.stdout.strip())
    except Exception: pass
    return 'su binary found: '+', '.join(sorted(set(found))) if found else 'No su binary detected; root access is not confirmed.'

def read_logcat():
    try:
        r=subprocess.run(['logcat','-d','-t','200'],capture_output=True,text=True,timeout=8)
        return (r.stdout[-10000:] or 'No entries returned.') if r.returncode==0 else 'logcat denied/unavailable: '+r.stderr[:250]
    except Exception as e: return 'Cannot read logcat: '+str(e)
