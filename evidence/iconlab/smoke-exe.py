import socket, subprocess, sys, time
exe = r"D:\10_project\translator\dist\翻译小助手.exe"
p = subprocess.Popen([exe])
up = False
for _ in range(20):
    time.sleep(0.5)
    try:
        s = socket.create_connection(("127.0.0.1", 51237), timeout=0.3); s.close(); up = True; break
    except Exception:
        pass
print("single_instance_port_up =", up)
out = subprocess.run(["tasklist"], capture_output=True).stdout.decode("gbk", "ignore")
alive = [l for l in out.splitlines() if "翻译小助手" in l]
print("process_rows =", len(alive))
subprocess.run(["taskkill", "/F", "/T", "/IM", "翻译小助手.exe"], capture_output=True)
print("ok" if up and alive else "FAIL")
