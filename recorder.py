import tkinter as tk
import subprocess, threading, time, os, sys
from datetime import datetime

SAVE_FOLDER = r"D:\rec\rec_videos"
FFMPEG      = "ffmpeg"

class RecorderWidget:
    def __init__(self):
        self.proc         = None
        self.paused       = False
        self.secs         = 0
        self.fps          = 60
        self.running      = False
        self.current_file = ""

        self.root = tk.Tk()
        self.root.title("")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-transparentcolor", "#0D0D10")
        self.root.config(bg="#0D0D10")
        self.root.resizable(False, False)

        self._build_ui()
        self._position()

        # drag bindings
        self._bind_drag(self.root)
        self._bind_drag(self.frame)
        self._bind_drag(self.dot)
        self._bind_drag(self.state_lbl)
        self._bind_drag(self.timer_lbl)

        # keyboard shortcuts (window must have focus — use global hotkey via after loop)
        self.root.bind_all("<Control-Alt-r>", lambda e: self.start_rec())
        self.root.bind_all("<Control-Alt-s>", lambda e: self.stop_rec())
        self.root.bind_all("<Control-Alt-p>", lambda e: self.toggle_pause())
        self.root.bind_all("<Control-Alt-q>", lambda e: self.root.destroy())

        self._blink_loop(True)
        self.root.mainloop()

    # ── UI ──────────────────────────────────────────────────────
    def _build_ui(self):
        self.frame = tk.Frame(self.root, bg="#0D0D10", cursor="fleur")
        self.frame.pack()

        def div():
            lbl = tk.Label(self.frame, text="│", bg="#0D0D10", fg="#444455",
                           font=("Courier New", 12), padx=0, cursor="fleur")
            lbl.pack(side="left")
            self._bind_drag(lbl)

        # Dot
        self.dot = tk.Label(self.frame, text="●", bg="#0D0D10", fg="#888899",
                            font=("Courier New", 10, "bold"), cursor="fleur")
        self.dot.pack(side="left", padx=(6, 1))

        # State label
        self.state_lbl = tk.Label(self.frame, text="IDLE", bg="#0D0D10", fg="#B0B0C0",
                                  font=("Courier New", 8, "bold"), cursor="fleur")
        self.state_lbl.pack(side="left", padx=(0, 4))

        div()

        # Timer
        self.timer_lbl = tk.Label(self.frame, text="00:00:00", bg="#0D0D10", fg="#E0E0F0",
                                  font=("Courier New", 10, "bold"), width=8, cursor="fleur")
        self.timer_lbl.pack(side="left", padx=3)

        div()

        # FPS 30
        self.fps30 = tk.Label(self.frame, text="30", bg="#0D0D10", fg="#A0A0B0",
                              font=("Courier New", 8), cursor="hand2")
        self.fps30.pack(side="left", padx=(4, 1))
        self.fps30.bind("<Button-1>", lambda e: self.set_fps(30))

        slash1 = tk.Label(self.frame, text="/", bg="#0D0D10", fg="#555566",
                          font=("Courier New", 8), cursor="fleur")
        slash1.pack(side="left")
        self._bind_drag(slash1)

        # FPS 60
        self.fps60 = tk.Label(self.frame, text="60", bg="#0D0D10", fg="#00D4AA",
                              font=("Courier New", 8, "bold"), cursor="hand2")
        self.fps60.pack(side="left", padx=(1, 1))
        self.fps60.bind("<Button-1>", lambda e: self.set_fps(60))

        slash2 = tk.Label(self.frame, text="/", bg="#0D0D10", fg="#555566",
                          font=("Courier New", 8), cursor="fleur")
        slash2.pack(side="left")
        self._bind_drag(slash2)

        # FPS 120
        self.fps120 = tk.Label(self.frame, text="120", bg="#0D0D10", fg="#A0A0B0",
                               font=("Courier New", 8), cursor="hand2")
        self.fps120.pack(side="left", padx=(1, 4))
        self.fps120.bind("<Button-1>", lambda e: self.set_fps(120))

        div()

        # Start button
        self.start_btn = tk.Label(self.frame, text="▶", bg="#0D0D10", fg="#00D4AA",
                                  font=("Courier New", 8, "bold"), cursor="hand2")
        self.start_btn.pack(side="left", padx=3)
        self.start_btn.bind("<Button-1>", lambda e: self.start_rec())

        div()

        # Pause button
        self.pause_btn = tk.Label(self.frame, text="⏸", bg="#0D0D10", fg="#A0A0B0",
                                  font=("Courier New", 8, "bold"), cursor="hand2")
        self.pause_btn.pack(side="left", padx=3)
        self.pause_btn.bind("<Button-1>", lambda e: self.toggle_pause())

        div()

        # Stop button
        self.stop_btn = tk.Label(self.frame, text="■", bg="#0D0D10", fg="#A0A0B0",
                                 font=("Courier New", 8, "bold"), cursor="hand2")
        self.stop_btn.pack(side="left", padx=(3, 6))
        self.stop_btn.bind("<Button-1>", lambda e: self.stop_rec())

    def _position(self):
        self.root.update_idletasks()
        sh = self.root.winfo_screenheight()
        w  = self.root.winfo_width()
        h  = self.root.winfo_height()
        self.root.geometry(f"{w}x{h}+8+{sh - 48 - h - 4}")

    def _bind_drag(self, widget):
        widget.bind("<ButtonPress-1>", self._drag_start)
        widget.bind("<B1-Motion>", self._drag_move)
        widget.bind("<ButtonRelease-1>", self._drag_end)

    def _drag_start(self, e):
        self._start_x = e.x_root
        self._start_y = e.y_root
        self._win_x = self.root.winfo_x()
        self._win_y = self.root.winfo_y()

    def _drag_move(self, e):
        dx = e.x_root - self._start_x
        dy = e.y_root - self._start_y
        self.root.geometry(f"+{self._win_x + dx}+{self._win_y + dy}")

    def _drag_end(self, e):
        try:
            self.root.lift()
            self.root.attributes("-topmost", True)
        except Exception:
            pass

    # ── Blink ───────────────────────────────────────────────────
    def _blink_loop(self, state):
        try:
            self.root.lift()
            self.root.attributes("-topmost", True)
        except Exception:
            pass
        if self.running and not self.paused:
            self.dot.config(fg="#FF3B3B" if state else "#330000")
        self.root.after(650, lambda: self._blink_loop(not state))

    # ── FPS ─────────────────────────────────────────────────────
    def set_fps(self, fps):
        if self.running:
            return
        self.fps = fps
        self.fps30.config(fg="#00D4AA" if fps==30 else "#A0A0B0",
                          font=("Courier New", 8, "bold" if fps==30 else "normal"))
        self.fps60.config(fg="#00D4AA" if fps==60 else "#A0A0B0",
                          font=("Courier New", 8, "bold" if fps==60 else "normal"))
        self.fps120.config(fg="#00D4AA" if fps==120 else "#A0A0B0",
                           font=("Courier New", 8, "bold" if fps==120 else "normal"))

    # ── Start ───────────────────────────────────────────────────
    def start_rec(self):
        if self.running:
            return
        os.makedirs(SAVE_FOLDER, exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.current_file = os.path.join(SAVE_FOLDER, f"{ts}_{self.fps}fps.mp4")

        cmd = [
            FFMPEG,
            "-f", "gdigrab", "-framerate", str(self.fps),
            "-draw_mouse", "1", "-i", "desktop",
            "-c:v", "h264_nvenc",
            "-preset", "p1",
            "-rc", "constqp", "-qp", "20",
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            self.current_file
        ]
        self.proc = subprocess.Popen(
            cmd, stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        self.running = True
        self.paused  = False
        self.secs    = 0

        self.state_lbl.config(text="REC",  fg="#FF3B3B")
        self.dot.config(fg="#FF3B3B")
        self.start_btn.config(fg="#555566")
        self.pause_btn.config(fg="#CCCCCC")
        self.stop_btn.config(fg="#FF6060")
        self.timer_lbl.config(fg="#FFFFFF")
        self._tick()

    # ── Stop ────────────────────────────────────────────────────
    def stop_rec(self):
        if not self.running:
            return
        self.running = False
        self.paused  = False
        if self.proc:
            try:
                self.proc.stdin.write(b"q")
                self.proc.stdin.flush()
                self.proc.wait(timeout=6)
            except Exception:
                self.proc.kill()
            self.proc = None

        self.secs = 0
        self.state_lbl.config(text="IDLE", fg="#B0B0C0")
        self.dot.config(fg="#888899")
        self.timer_lbl.config(text="00:00:00", fg="#E0E0F0")
        self.start_btn.config(fg="#00D4AA")
        self.pause_btn.config(text="⏸", fg="#A0A0B0")
        self.stop_btn.config(fg="#A0A0B0")

    # ── Pause ───────────────────────────────────────────────────
    def toggle_pause(self):
        if not self.running or not self.proc:
            return
        import ctypes
        kernel = ctypes.windll.kernel32
        ntdll  = ctypes.windll.ntdll
        handle = kernel.OpenProcess(0x1F0FFF, False, self.proc.pid)

        self.paused = not self.paused
        if self.paused:
            ntdll.NtSuspendProcess(handle)
            self.pause_btn.config(text="▶", fg="#FFAA00")
            self.state_lbl.config(text="PAU",  fg="#FFAA00")
            self.dot.config(fg="#FFAA00")
        else:
            ntdll.NtResumeProcess(handle)
            self.pause_btn.config(text="⏸", fg="#CCCCCC")
            self.state_lbl.config(text="REC",  fg="#FF3B3B")
            self.dot.config(fg="#FF3B3B")
        kernel.CloseHandle(handle)

    # ── Timer tick ──────────────────────────────────────────────
    def _tick(self):
        if not self.running:
            return
        if not self.paused:
            self.secs += 1
            h = self.secs // 3600
            m = (self.secs % 3600) // 60
            s = self.secs % 60
            self.timer_lbl.config(text=f"{h:02d}:{m:02d}:{s:02d}")
        self.root.after(1000, self._tick)

if __name__ == "__main__":
    RecorderWidget()
