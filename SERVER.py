import socket
import cv2
import numpy as np
import threading
import struct
import signal
import sys
import time
import tkinter as tk
from PIL import Image, ImageTk


# ──────────────────────────────────────────────
# Shared stop event
# ──────────────────────────────────────────────
stop_event = threading.Event()


def signal_handler(sig, frame):
    print("\n[!] Shutting down…")
    stop_event.set()


signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)


# ──────────────────────────────────────────────
# Stream receiver
# ──────────────────────────────────────────────
class StreamReceiver:
    def __init__(self, port, label, on_frame):
        self.port = port
        self.label = label
        self.on_frame = on_frame
        self._sock = None
        self._conn = None

    def recv_all(self, sock, n):
        data = b""

        while len(data) < n:
            if stop_event.is_set():
                raise ConnectionError("Stop requested.")

            chunk = sock.recv(n - len(data))

            if not chunk:
                raise ConnectionError("Socket closed.")

            data += chunk

        return data

    def run(self):
        try:
            self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self._sock.settimeout(1.0)

            self._sock.bind(("0.0.0.0", self.port))
            self._sock.listen(1)

            print(f"[*] {self.label} listening on port {self.port}")

        except Exception as e:
            print(f"[!] {self.label} bind error: {e}")
            return

        while not stop_event.is_set():
            try:
                conn, addr = self._sock.accept()

                conn.settimeout(2.0)

                print(f"[+] {self.label} connected from {addr}")

                self._conn = conn

                self._recv_loop(conn)

                conn.close()

                self._conn = None

                print(f"[-] {self.label} disconnected.")

            except socket.timeout:
                continue

            except Exception as e:
                if not stop_event.is_set():
                    print(f"[!] {self.label} accept error: {e}")

        if self._sock:
            self._sock.close()

    def _recv_loop(self, conn):
        while not stop_event.is_set():
            try:
                raw_len = self.recv_all(conn, 4)

                frame_len = struct.unpack(">I", raw_len)[0]

                frame_bytes = self.recv_all(conn, frame_len)

                img = np.frombuffer(frame_bytes, dtype=np.uint8)

                frame = cv2.imdecode(img, cv2.IMREAD_COLOR)

                if frame is not None:
                    self.on_frame(frame)

            except socket.timeout:
                continue

            except Exception:
                break

    def stop(self):
        for obj in (self._conn, self._sock):
            if obj:
                try:
                    obj.close()
                except:
                    pass


# ──────────────────────────────────────────────
# GUI THEME
# ──────────────────────────────────────────────
BG = "#0a0a0a"
PANEL = "#111111"
GREEN = "#00ff41"
DIM = "#005514"
ACCENT = "#003300"

FONT_M = ("Courier New", 10, "bold")
FONT_S = ("Courier New", 8)


# ──────────────────────────────────────────────
# GUI
# ──────────────────────────────────────────────
class HackerGUI:

    def __init__(self, root: tk.Tk):

        self.root = root

        root.title("// REMOTE VIEWER //")
        root.configure(bg=BG)
        root.resizable(True, True)

        # Window size
        sw = root.winfo_screenwidth()
        sh = root.winfo_screenheight()

        w = int(sw * 0.85)
        h = int(sh * 0.85)

        x = (sw - w) // 2
        y = (sh - h) // 2

        root.geometry(f"{w}x{h}+{x}+{y}")

        root.minsize(900, 500)

        # ──────────────────────────────────────
        # TITLE
        # ──────────────────────────────────────
        tk.Label(
            root,
            text="▓▓  ATHENA  IS WATCHING  ▓▓",
            fg=GREEN,
            bg=BG,
            font=("Courier New", 14, "bold")
        ).pack(fill="x", pady=(8, 0))

        tk.Frame(
            root,
            bg=DIM,
            height=1
        ).pack(fill="x", padx=12, pady=(2, 4))

        # ──────────────────────────────────────
        # RESIZABLE PANELS
        # ──────────────────────────────────────
        paned = tk.PanedWindow(
            root,
            orient=tk.HORIZONTAL,
            sashwidth=6,
            bg=BG,
            bd=0,
            relief="flat",
            sashrelief="flat"
        )

        paned.pack(
            fill="both",
            expand=True,
            padx=8,
            pady=4
        )

        # Webcam panel
        webcam_container = tk.Frame(paned, bg=BG)

        self._webcam_canvas, \
        self._webcam_fps, \
        self._webcam_status = self._make_panel(
            webcam_container,
            "[ WEBCAM FEED ]"
        )

        paned.add(webcam_container, minsize=260)

        # Screen panel
        screen_container = tk.Frame(paned, bg=BG)

        self._screen_canvas, \
        self._screen_fps, \
        self._screen_status = self._make_panel(
            screen_container,
            "[ SCREEN MIRROR ]"
        )

        paned.add(screen_container, minsize=500)

        # Initial split
        root.update_idletasks()

        total_width = root.winfo_width()

        paned.sash_place(
            0,
            int(total_width * 0.24),
            0
        )

        # ──────────────────────────────────────
        # STATUS BAR
        # ──────────────────────────────────────
        bar = tk.Frame(root, bg=ACCENT)

        bar.pack(
            fill="x",
            padx=8,
            pady=(2, 6)
        )

        self._clock_var = tk.StringVar(
            value="UPTIME  00:00:00"
        )

        tk.Label(
            bar,
            textvariable=self._clock_var,
            fg=GREEN,
            bg=ACCENT,
            font=FONT_S
        ).pack(side="left", padx=8, pady=2)

        tk.Label(
            bar,
            text="CTRL+C → SHUTDOWN",
            fg=DIM,
            bg=ACCENT,
            font=FONT_S
        ).pack(side="right", padx=8)

        # State
        self._webcam_frame = None
        self._screen_frame = None

        self._lock_w = threading.Lock()
        self._lock_s = threading.Lock()

        self._w_times = []
        self._s_times = []

        self._start = time.time()

        self._update()

    # ──────────────────────────────────────────
    # PANEL FACTORY
    # ──────────────────────────────────────────
    def _make_panel(self, parent, title):

        outer = tk.Frame(
            parent,
            bg=PANEL,
            highlightbackground=DIM,
            highlightthickness=1
        )

        outer.pack(
            fill="both",
            expand=True,
            padx=4,
            pady=4
        )

        outer.columnconfigure(0, weight=1)
        outer.rowconfigure(1, weight=1)

        tk.Label(
            outer,
            text=title,
            fg=GREEN,
            bg=PANEL,
            font=FONT_M
        ).grid(
            row=0,
            column=0,
            pady=(6, 2)
        )

        canvas = tk.Label(
            outer,
            bg="#050505",
            text="WAITING FOR SIGNAL…",
            fg=DIM,
            font=FONT_M
        )

        canvas.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=4,
            pady=4
        )

        bottom = tk.Frame(
            outer,
            bg=PANEL
        )

        bottom.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=6,
            pady=(0, 6)
        )

        fps_var = tk.StringVar(value="FPS: --")

        tk.Label(
            bottom,
            textvariable=fps_var,
            fg=DIM,
            bg=PANEL,
            font=FONT_S
        ).pack(side="left")

        status_var = tk.StringVar(value="● OFFLINE")

        tk.Label(
            bottom,
            textvariable=status_var,
            fg="#ff2200",
            bg=PANEL,
            font=FONT_S
        ).pack(side="right")

        return canvas, fps_var, status_var

    # ──────────────────────────────────────────
    # FRAME CALLBACKS
    # ──────────────────────────────────────────
    def push_webcam(self, frame):
        with self._lock_w:
            self._webcam_frame = frame

        self._w_times.append(time.time())

    def push_screen(self, frame):
        with self._lock_s:
            self._screen_frame = frame

        self._s_times.append(time.time())

    # ──────────────────────────────────────────
    # MAIN UPDATE LOOP
    # ──────────────────────────────────────────
    def _update(self):

        now = time.time()

        with self._lock_w:
            webcam_frame = self._webcam_frame

        with self._lock_s:
            screen_frame = self._screen_frame

        self._render(
            webcam_frame,
            self._webcam_canvas,
            self._webcam_fps,
            self._webcam_status,
            self._w_times,
            now
        )

        self._render(
            screen_frame,
            self._screen_canvas,
            self._screen_fps,
            self._screen_status,
            self._s_times,
            now
        )

        elapsed = int(now - self._start)

        h, r = divmod(elapsed, 3600)
        m, s = divmod(r, 60)

        self._clock_var.set(
            f"UPTIME  {h:02d}:{m:02d}:{s:02d}"
        )

        if stop_event.is_set():
            self.root.destroy()
        else:
            self.root.after(33, self._update)

    # ──────────────────────────────────────────
    # RENDER FRAME
    # ──────────────────────────────────────────
    def _render(
        self,
        frame,
        canvas,
        fps_var,
        status_var,
        times,
        now
    ):

        times[:] = [
            t for t in times
            if now - t < 1.0
        ]

        if frame is None:
            fps_var.set("FPS: --")

            status_var.set("● OFFLINE")

            canvas.configure(
                image="",
                text="WAITING FOR SIGNAL…",
                fg=DIM
            )

            return

        # Canvas size
        cw = canvas.winfo_width()
        ch = canvas.winfo_height()

        if cw < 2 or ch < 2:
            cw, ch = 320, 240

        rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        h, w = rgb.shape[:2]

        scale = min(cw / w, ch / h)

        new_w = int(w * scale)
        new_h = int(h * scale)

        resized = cv2.resize(
            rgb,
            (new_w, new_h)
        )

        # Black background
        canvas_img = np.zeros(
            (ch, cw, 3),
            dtype=np.uint8
        )

        x_offset = (cw - new_w) // 2
        y_offset = (ch - new_h) // 2

        canvas_img[
            y_offset:y_offset + new_h,
            x_offset:x_offset + new_w
        ] = resized

        pil = Image.fromarray(canvas_img)

        photo = ImageTk.PhotoImage(pil)

        canvas.configure(
            image=photo,
            text=""
        )

        canvas.image = photo

        fps_var.set(
            f"FPS: {len(times):2d}"
        )

        status_var.set("● LIVE")


# ──────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────
def main():

    root = tk.Tk()

    gui = HackerGUI(root)

    receivers = [
        StreamReceiver(
            4445,
            "Webcam",
            gui.push_webcam
        ),

        StreamReceiver(
            4446,
            "Screen Mirror",
            gui.push_screen
        )
    ]

    for r in receivers:
        threading.Thread(
            target=r.run,
            daemon=True
        ).start()

    try:
        root.mainloop()

    except KeyboardInterrupt:
        pass

    finally:
        stop_event.set()

        for r in receivers:
            r.stop()

        print("[*] Server stopped.")

        sys.exit(0)


if __name__ == "__main__":
    main()