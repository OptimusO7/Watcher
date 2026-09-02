import socket
import cv2
import numpy as np
import threading
import struct
import time

import mss


class Client:
    def __init__(self, host, port):
        self.host   = host
        self.port   = port          # kept for future use / symmetry; not connected to
        self.webcam_socket = None
        self.screen_socket = None
        self.running = True

    # ──────────────────────────────────────────
    #  Connect
    # ──────────────────────────────────────────
    def connect(self):
        # Webcam socket → port 4445
        try:
            self.webcam_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.webcam_socket.connect((self.host, 4445))
            print("[+] Connected to webcam server.")
        except Exception as e:
            print(f"[!] Webcam connect error: {e}")
            self.webcam_socket = None

        # Screen mirror socket → port 4446
        try:
            self.screen_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.screen_socket.connect((self.host, 4446))
            print("[+] Connected to screen mirror server.")
        except Exception as e:
            print(f"[!] Screen connect error: {e}")
            self.screen_socket = None

    # ──────────────────────────────────────────
    #  Helpers
    # ──────────────────────────────────────────
    def send_frame(self, sock, frame_bytes):
        """Send a 4-byte big-endian length prefix then the frame data."""
        sock.sendall(struct.pack(">I", len(frame_bytes)))
        sock.sendall(frame_bytes)

    # ──────────────────────────────────────────
    #  Webcam streaming loop
    # ──────────────────────────────────────────
    def webcam_loop(self):
        if not self.webcam_socket:
            print("[!] Webcam socket unavailable — skipping.")
            return

        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("[!] Could not open webcam.")
            return

        try:
            while self.running:
                ret, frame = cap.read()
                if not ret:
                    time.sleep(0.05)
                    continue
                success, buf = cv2.imencode(
                    ".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 50]
                )
                if success:
                    self.send_frame(self.webcam_socket, buf.tobytes())
        except Exception as e:
            print(f"[!] Webcam stream error: {e}")
        finally:
            cap.release()

    # ──────────────────────────────────────────
    #  Screen mirror streaming loop
    # ──────────────────────────────────────────
    def screen_loop(self):
        if not self.screen_socket:
            print("[!] Screen mirror socket unavailable — skipping.")
            return

        try:
            with mss.mss() as sct:
                monitor = sct.monitors[1]   # primary monitor
                while self.running:
                    screenshot = sct.grab(monitor)

                    frame = np.array(screenshot)
                    frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
                    frame = cv2.resize(frame, (1280, 720),
                                       interpolation=cv2.INTER_LINEAR)

                    success, buf = cv2.imencode(
                        ".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 40]
                    )
                    if success:
                        self.send_frame(self.screen_socket, buf.tobytes())

                    time.sleep(1 / 15)      # ~15 fps
        except Exception as e:
            print(f"[!] Screen mirror error: {e}")

    # ──────────────────────────────────────────
    #  Entry point
    # ──────────────────────────────────────────
    def start(self):
        self.connect()

        if not self.webcam_socket and not self.screen_socket:
            print("[!] Could not connect to any server. Is SERVER.py running?")
            return

        threads = [
            threading.Thread(target=self.webcam_loop, daemon=True),
            threading.Thread(target=self.screen_loop,  daemon=True),
        ]
        for t in threads:
            t.start()

        try:
            while self.running:
                time.sleep(0.5)
        except KeyboardInterrupt:
            print("\n[!] Shutting down client…")
        finally:
            self.close()

    def close(self):
        self.running = False
        for sock in (self.webcam_socket, self.screen_socket):
            if sock:
                try:
                    sock.close()
                except Exception:
                    pass
        print("[*] Client stopped.")


if __name__ == "__main__":
    client = Client("192.168.137.1", 4444)
    client.start()