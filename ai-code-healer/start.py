import os
import sys
import time
import socket
import subprocess
import threading
import webbrowser

# Ensure ai-code-healer is on sys.path
root_dir = os.path.dirname(os.path.abspath(__file__))
healer_dir = os.path.join(root_dir, "ai-code-healer")
sys.path.insert(0, healer_dir)

def free_port_if_in_use(port=8080):
    """Automatically frees the port if a previous server instance was left running."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) == 0:
                print(f"[Self-Healing] Port {port} is currently busy. Automatically clearing stale process...")
                cmd = f'powershell -Command "Get-NetTCPConnection -LocalPort {port} -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess"'
                output = subprocess.check_output(cmd, shell=True, text=True).strip()
                for pid in output.split():
                    if pid.isdigit() and int(pid) != os.getpid():
                        subprocess.run(f"taskkill /PID {pid} /F", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                time.sleep(1)
    except Exception:
        pass

def launch_browser():
    time.sleep(1.2)
    webbrowser.open("http://localhost:8080")

if __name__ == "__main__":
    print("=" * 65)
    print("🚀 LAUNCHING AI CODE HEALER DASHBOARD")
    print("=" * 65)

    free_port_if_in_use(8080)

    print("-> Web Dashboard: http://localhost:8080")
    print("-> Opening browser automatically...")
    print("=" * 65)

    threading.Thread(target=launch_browser, daemon=True).start()

    from web.server import app
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080, log_level="info")
