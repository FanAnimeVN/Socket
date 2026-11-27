"""
tests/capture_wireshark_wsl.py - Chạy thử 2 nút mạng thật (Windows 11 <-> Ubuntu WSL2), bắt gói và chụp Wireshark 4.6.4.

Cách dùng:
    1) Chạy thử nghiệm 2 nút Windows 11 (172.30.160.1) <-> Ubuntu WSL2 (172.30.173.98), bắt gói eth0,
       kiểm thử SHA-256 truyền file 5 MB và chạy pty kiểm thử termios trên Linux:
       python tests/capture_wireshark_wsl.py --run-2hosts
    2) Chụp ảnh thô Wireshark 4.6.4 trong WSL Xvfb từ file .pcapng:
       python tests/capture_wireshark_wsl.py --shot --pcap docs/evidence/lanchat_2hosts.pcapng
"""
import argparse
import hashlib
import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE_DIR = ROOT / "docs" / "evidence"
IMG_DIR = ROOT / "docs" / "img"
BCAST = "172.30.175.255"
PCAP_WIN = EVIDENCE_DIR / "lanchat_2hosts.pcapng"
PCAP_WSL = "/mnt/d/Projects/Socket/docs/evidence/lanchat_2hosts.pcapng"
LOG_PATH = EVIDENCE_DIR / "two_hosts_test.txt"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


class PeerProc:
    """Điều khiển một tiến trình lanchat.py (trên Windows hoặc bên trong Ubuntu WSL2)."""

    def __init__(self, name, cmd, cwd=ROOT):
        self.name = name
        self.lines = []
        env = dict(os.environ, PYTHONIOENCODING="utf-8")
        self.proc = subprocess.Popen(
            cmd, cwd=cwd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1,
        )
        self._reader = threading.Thread(target=self._read_loop, daemon=True)
        self._reader.start()

    def _read_loop(self):
        for line in self.proc.stdout:
            self.lines.append(line.rstrip("\r\n"))

    def say(self, text):
        self.proc.stdin.write(text + "\n")
        self.proc.stdin.flush()

    def wait_for(self, needle, timeout=15.0):
        end = time.time() + timeout
        while time.time() < end:
            if any(needle in ln for ln in self.lines):
                return True
            time.sleep(0.15)
        return False

    def stop(self, graceful=True):
        if self.proc.poll() is None:
            if graceful:
                try:
                    self.say("/quit")
                    self.proc.wait(timeout=4)
                    return
                except Exception:
                    pass
            self.proc.kill()
            self.proc.wait(timeout=4)


def run_linux_pty_check():
    """Chạy kiểm tra nhánh termios (gõ từng phím khi tin đến) trực tiếp trên Ubuntu WSL2."""
    script = r"""
import os, pty, select, subprocess, time
REPO = "/mnt/d/Projects/Socket"
p2 = subprocess.Popen(["python3", "lanchat.py", "--name", "PtyPeer", "--port", "5012", "--bcast", "127.255.255.255"],
                      cwd=REPO, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, text=True)
pid, fd = pty.fork()
if pid == 0:
    os.chdir(REPO)
    os.execvp("python3", ["python3", "lanchat.py", "--name", "PtyCon", "--port", "5011", "--bcast", "127.255.255.255"])
def drain(sec):
    out, end = [], time.time() + sec
    while time.time() < end:
        r, _, _ = select.select([fd], [], [], 0.1)
        if r:
            try:
                d = os.read(fd, 4096)
                if d: out.append(d)
                else: break
            except OSError: break
    return b"".join(out).decode("utf-8", errors="replace")
try:
    drain(5.5)
    p2.stdin.write("/chat PtyCon\n"); p2.stdin.flush()
    os.write(fd, b"/chat PtyPeer\n"); drain(1.2)
    os.write(fd, b"you can che"); drain(0.4)
    p2.stdin.write("ok linux termios\n"); p2.stdin.flush()
    mid = drain(1.2)
    os.write(fd, b"\x7f\x7fck UTF8\n"); drain(1.0)
    os.write(fd, b"/quit\n"); drain(1.0)
    p2.stdin.write("/quit\n"); p2.stdin.flush()
    ok = ("ok linux termios" in mid and "you can che" in mid)
    print("LINUX_TERMIOS_OK=" + str(ok))
finally:
    try: os.close(fd)
    except OSError: pass
    os.waitpid(pid, 0)
    if p2.poll() is None: p2.kill()
"""
    res = subprocess.run(["wsl", "-d", "Ubuntu", "--", "python3", "-"],
                         input=script.replace("\r\n", "\n"), capture_output=True, text=True, timeout=30)
    return res.stdout.strip()


def run_two_hosts():
    """Chạy kịch bản đầy đủ giữa Windows 11 (172.30.160.1) và Ubuntu WSL2 (172.30.173.98)."""
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    if PCAP_WIN.exists():
        PCAP_WIN.unlink()

    cap = subprocess.Popen(
        ["wsl", "-d", "Ubuntu", "-u", "root", "--", "dumpcap", "-i", "eth0", "-F", "pcapng", "-w", PCAP_WSL],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )
    time.sleep(1.5)
    sample_5mb = Path(tempfile.gettempdir()) / "lanchat_5mb_test.bin"
    sample_5mb.write_bytes(os.urandom(5 * 1024 * 1024))
    src_hash = sha256_file(sample_5mb)
    recv_file = ROOT / "downloads" / sample_5mb.name
    if recv_file.exists():
        recv_file.unlink()

    huy = PeerProc("Huy(Win11)", [sys.executable, "-u", "lanchat.py", "--name", "Huy", "--port", "5000", "--bcast", BCAST])
    ngoc = PeerProc("Ngoc(Ubuntu)", ["wsl", "-d", "Ubuntu", "--", "python3", "-u", "/mnt/d/Projects/Socket/lanchat.py",
                                     "--name", "Ngoc", "--port", "5000", "--bcast", BCAST])
    phong = PeerProc("Phong(Ubuntu)", ["wsl", "-d", "Ubuntu", "--", "python3", "-u", "/mnt/d/Projects/Socket/lanchat.py",
                                       "--name", "Phong", "--port", "5002", "--bcast", BCAST])
    try:
        assert huy.wait_for("Ngoc is online", 12) and huy.wait_for("Phong is online", 12), "Discovery failed"
        assert ngoc.wait_for("Huy is online", 12), "Reverse discovery failed"
        huy.say("/list"); time.sleep(0.5)
        huy.say("/status away"); assert ngoc.wait_for("Huy is now away", 5)
        huy.say("/status online"); assert ngoc.wait_for("Huy is now online", 5)
        huy.say("/chat Ngoc"); assert huy.wait_for("Connected to Ngoc", 6)
        huy.say("Xin chào Ngọc | test 2 máy"); assert ngoc.wait_for("New message from Huy (1 unread)", 6)
        ngoc.say("/chat Huy"); assert ngoc.wait_for("Xin chào Ngọc | test 2 máy", 6)
        ngoc.say("Đã nhận từ Ubuntu!"); assert huy.wait_for("Đã nhận từ Ubuntu!", 6)

        phong.say("/chat Huy"); assert phong.wait_for("Connected to Huy", 6)
        phong.say("Tin từ máy thứ 3"); assert huy.wait_for("New message from Phong (1 unread)", 6)

        huy.say(f"/send {sample_5mb}")
        time.sleep(0.05)
        huy.say("chat trong lúc gửi file 5MB")
        assert ngoc.wait_for("100%", 25) or ngoc.wait_for("saved in downloads/", 25)
        assert huy.wait_for("100%  Done.", 25)
        assert ngoc.wait_for("chat trong lúc gửi file 5MB", 10)
        time.sleep(0.4)
        dst_hash = sha256_file(recv_file)
        assert src_hash == dst_hash, f"SHA-256 mismatch: {src_hash} != {dst_hash}"

        for bad in ("/foo", "/send no_such_file.xyz", "/chat Nobody", "/chat Huy"):
            huy.say(bad); time.sleep(0.3)
        phong.stop(graceful=False)
        assert huy.wait_for("Phong disconnected", 8)
        assert huy.wait_for("Phong went offline", 14)
        huy.say("/chat Phong"); time.sleep(0.5)
        huy.say("/leave"); time.sleep(0.5)
        huy.stop(graceful=True); ngoc.stop(graceful=True)
        time.sleep(1.5)
    finally:
        for p in (huy, ngoc, phong):
            p.stop(graceful=False)
        subprocess.run(["wsl", "-d", "Ubuntu", "-u", "root", "--", "pkill", "-INT", "dumpcap"], capture_output=True)
        cap.wait(timeout=8)
        sample_5mb.unlink(missing_ok=True)
        recv_file.unlink(missing_ok=True)

    pty_res = run_linux_pty_check()
    report = [
        "MINH CHUNG 2 NUT MANG KHAC HDH: Windows 11 (172.30.160.1) <-> Ubuntu 26.04 WSL2 (172.30.173.98)",
        f"Broadcast: {BCAST} | SHA-256 (5 MB): {src_hash} == {dst_hash} (MATCH)",
        f"Linux termios pty check: {pty_res}", "",
        "=== HUY (Windows 11 - 172.30.160.1:5000) ===", *huy.lines, "",
        "=== NGOC (Ubuntu 26.04 - 172.30.173.98:5000) ===", *ngoc.lines,
    ]
    LOG_PATH.write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"XONG 2-host test! PCAP: {PCAP_WIN.stat().st_size // 1024} KB | Log: {LOG_PATH}")
    print(f"SHA-256 MATCH: {src_hash} | {pty_res}")


def take_raw_wireshark_shots(pcap_win_path, chat_stream_idx):
    """Mở Wireshark 4.6.4 trong WSL Xvfb và chụp 2 ảnh thô UDP + TCP handshake."""
    p = Path(pcap_win_path).resolve()
    pcap_wsl = f"/mnt/{p.drive[0].lower()}/" + p.as_posix().split(":/", 1)[1]
    runner = f"""
import os, subprocess, time
from pathlib import Path
PCAP = {pcap_wsl!r}
OUT = Path("/mnt/d/Projects/Socket/docs/img")
def write_prefs(bytes_show, up, lo):
    d = Path.home() / ".config/wireshark"; d.mkdir(parents=True, exist_ok=True)
    (d / "recent_common").write_text("gui.geometry_main_x: 0\\ngui.geometry_main_y: 0\\ngui.geometry_main_width: 1440\\ngui.geometry_main_height: 934\\ngui.geometry_main_maximized: false\\n")
    (d / "recent").write_text(f"gui.packet_list_show: true\\ngui.tree_view_show: true\\ngui.byte_view_show: {{bytes_show}}\\ngui.geometry_main_upper_pane: {{up}}\\ngui.geometry_main_lower_pane: {{lo}}\\n")
def wait_win():
    end = time.time() + 12
    while time.time() < end:
        r = subprocess.run(["xdotool", "search", "--onlyvisible", "--class", "Wireshark"], capture_output=True, text=True)
        ids = [x.strip() for x in r.stdout.splitlines() if x.strip()]
        if ids: return ids[0]
        time.sleep(0.25)
    raise RuntimeError("No Wireshark window")
def shot(filt, frame_no, name, bytes_show, up, lo, click_y, keys):
    write_prefs(bytes_show, up, lo)
    cmd = ["wireshark", "-r", PCAP, "-Y", filt, "-o", "gui.layout_type:1", "-o", "gui.ask_unsaved:FALSE",
           "-o", "gui.update.enabled:FALSE", "-o", "tcp.relative_sequence_numbers:TRUE", "-o", "tcp.analyze_sequence_numbers:TRUE"]
    if frame_no: cmd.extend(["-g", str(frame_no)])
    ws = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        wid = wait_win()
        subprocess.run(["xdotool", "windowactivate", "--sync", wid], check=False)
        subprocess.run(["xdotool", "windowmove", wid, "0", "0"], check=False)
        subprocess.run(["xdotool", "windowsize", wid, "1440", "934"], check=False)
        time.sleep(0.9)
        if keys:
            subprocess.run(["xdotool", "mousemove", "220", str(click_y), "click", "1"], check=False)
            time.sleep(0.2)
            subprocess.run(["xdotool", "key", "--delay", "40"] + keys, check=False)
            time.sleep(0.4)
        subprocess.run(["scrot", "-o", str(OUT / name)], check=True)
        print("SHOT_OK:", name)
    finally:
        ws.terminate(); ws.wait(timeout=5)
os.environ["DISPLAY"] = ":99"; os.environ["QT_QPA_PLATFORM"] = "xcb"
xv = subprocess.Popen(["Xvfb", ":99", "-screen", "0", "1440x960x24"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(0.8)
ob = subprocess.Popen(["openbox"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(0.8)
try:
    shot("udp.port == 9999", None, "_raw_udp_broadcast.png", "true", 160, 470, 300, ["Home", "Down", "Down", "Down", "Down", "Right", "Up", "Right", "Up", "Right"])
    shot(f"tcp.stream eq {chat_stream_idx}", None, "_raw_tcp_handshake.png", "false", 190, 620, 330, ["Home", "Down", "Down", "Down", "Right"])
finally:
    ob.terminate(); xv.terminate()
"""
    res = subprocess.run(["wsl", "-d", "Ubuntu", "--", "python3", "-"], input=runner, capture_output=True, text=True, timeout=90)
    print(res.stdout, res.stderr)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Chạy test 2 nút mạng và chụp ảnh Wireshark 4.6.4.")
    p.add_argument("--run-2hosts", action="store_true")
    p.add_argument("--shot", action="store_true")
    p.add_argument("--pcap", default=str(PCAP_WIN))
    p.add_argument("--stream", type=int, default=0)
    args = p.parse_args()
    if args.run_2hosts:
        run_two_hosts()
    if args.shot:
        take_raw_wireshark_shots(args.pcap, args.stream)
    return 0


if __name__ == "__main__":
    sys.exit(main())
