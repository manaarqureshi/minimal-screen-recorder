# Premium Minimal Screen Recorder

A sleek, hardware-accelerated, ultra-compact floating screen recorder widget for Windows. Built with Python and Tkinter, it utilizes **NVIDIA NVENC** (via FFmpeg) to record high-framerate video directly from the GPU with **zero CPU/GPU overhead**, making it perfect for recording high-end gaming, streaming, or smooth tutorials.

![Sleek UI Demo](https://raw.githubusercontent.com/username/repository/main/demo.png) *(Note: Replace with your repository screenshot link once uploaded!)*

---

## ✨ Features

- **Hardware Accelerated Encoding**: Uses NVIDIA NVENC (`h264_nvenc`) to offload 100% of video encoding onto the GPU's dedicated physical chip, leaving your gaming/rendering cores and CPU completely untouched.
- **Ultra-Compact Floating Widget**: Minimalist and gorgeous dark control panel that floats elegantly right above your Windows taskbar.
- **Smooth Window Dragging**: Custom smooth drag-and-move logic utilizing absolute screen coordinates, with a `fleur` (4-way move) cursor hover indicator.
- **Topmost Screen Locking**: Integrated dual-layered topmost locking mechanism that ensures the widget never disappears behind other windows or screenshot overlays (like Snipping Tool).
- **Multiple FPS Options**: Quickly toggle between **30**, **60**, and **120 FPS** with a single click.
- **Global Keyboard Hotkeys**: Control your recording using global shortcuts when the window is in focus.

---

## 🎹 Hotkeys

| Action | Shortcut | Description |
|---|---|---|
| **Start Recording** | `Ctrl + Alt + R` | Begins capturing the screen. |
| **Pause / Resume** | `Ctrl + Alt + P` | Toggles between pause and resume states. |
| **Stop Recording** | `Ctrl + Alt + S` | Stops capturing and saves the file. |
| **Close Widget** | `Ctrl + Alt + Q` | Closes the recorder completely. |

---

## 🛠️ Prerequisites

1. **Python 3.x**: Make sure Python is installed.
2. **NVIDIA GPU**: NVENC requires an NVIDIA graphics card (GeForce GTX/RTX).
3. **FFmpeg**: You must have FFmpeg installed and added to your system's `PATH`.
   - To verify FFmpeg is installed, open Command Prompt and run:
     ```cmd
     ffmpeg -version
     ```

---

## 🚀 How to Run

1. Clone or download this repository.
2. Open a terminal/command prompt in the project folder and run:
   ```bash
   python recorder.py
   ```

---

## 📂 Video Destination

By default, recorded videos are automatically saved as high-quality, fast-start MP4 files in:
`D:\rec\rec_videos\`

You can easily modify the `SAVE_FOLDER` variable at the top of `recorder.py` to change the destination directory.

---

## 📝 Code Overview

- **`recorder.py`**: The entire implementation of the Tkinter floating window, dragging system, auto-recovery loop, state transitions, and asynchronous subprocess handling for FFmpeg.

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to check out the issues page or submit pull requests.
