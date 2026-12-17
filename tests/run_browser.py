import subprocess,sys
with subprocess.Popen([sys.argv[1],'tests/servers.py'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
    try:
        assert proc.stdout.readline().strip()==b'ready'
        subprocess.run([sys.executable,'tests/browser.py'],check=True)
    finally:
        proc.stdin.close()
        proc.wait(timeout=10)
