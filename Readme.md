![WATCHER Controller](screenshots/watcher_banner2.png)
# WATCHER

<p align="center">
  **Monitor · Detect · Track · Protect**
</p>

<p align="center">
  A cross-platform remote monitoring toolkit with live webcam, screen mirroring, and microphone visualization.
</p>

---

## Overview

**WATCHER** is a two-component remote monitoring toolkit designed for authorized monitoring and testing in environments where the operator has permission to access the monitored device.

It uses a client-server architecture to capture and transmit live media streams between two machines.

The project consists of two primary components:

- **`server.py` — Controller:** Hosts incoming connections, manages communication, and provides a graphical interface for viewing live webcam footage, screen activity, and microphone waveforms. It also includes a command-line builder for configuring and generating client scripts.
- **`reverse.py` — Client:** Runs on the monitored machine and captures webcam, screen, and microphone data for transmission to the controller.

WATCHER supports two communication protocols:

- **TCP:** Raw socket-based communication.
- **HTTP:** HTTP-based communication using Flask.

All monitoring must be conducted with the device owner's informed authorization.

---

## Features

| Feature | Description |
|---|---|
| Live Webcam | View incoming webcam streams. |
| Screen Mirroring | Display the monitored machine's screen. |
| Microphone Monitoring | Visualize incoming microphone audio. |
| Audio Playback | Play incoming audio through the controller's speakers. |
| TCP Communication | Support raw socket-based streaming. |
| HTTP Communication | Support HTTP-based streaming through Flask. |
| CLI Builder | Configure and generate client scripts from the terminal. |
| Client Compilation | Optionally compile the client into standalone binaries. |
| Cross-Platform | Supports Windows and Linux environments. |
| Live Connection Detection | Detect incoming streams during server initialization. |

---

## Screenshots

### 1. WATCHER Controller

<!-- Upload your main application screenshot below -->

![WATCHER Controller](screenshots/watcher-main.png)

### 2. Webcam Monitoring

<!-- Upload webcam interface screenshot below -->

![Webcam Monitoring](screenshots/watcher-webcam.png)

### 3. Screen Mirroring

<!-- Upload screen mirroring screenshot below -->

![Screen Mirroring](screenshots/watcher-screen.png)

### 4. Microphone Visualization

<!-- Upload microphone waveform screenshot below -->

![Microphone Visualization](screenshots/watcher-microphone.png)

### 5. CLI Builder

<!-- Upload terminal builder screenshot below -->

![CLI Builder](screenshots/watcher-builder.png)

---

## Architecture

WATCHER follows a client-server architecture.

```text
              CONTROLLER MACHINE
             ┌─────────────────────┐
             │      server.py      │
             │                     │
             │    CLI Builder      │
             │    Stream Manager   │
             │    Monitoring GUI   │
             └──────────┬──────────┘
                        │
                 TCP / HTTP
                        │
             ┌──────────▼──────────┐
             │    Authorized       │
             │   Monitoring Client │
             │                     │
             │     reverse.py      │
             │                     │
             │    Webcam           │
             │    Screen           │
             │    Microphone       │
             └─────────────────────┘
```

### Project Structure

```text
WATCHER/
│
├── server.py
├── reverse.py
├── requirements.txt
├── README.md
│
├── screenshots/
│   ├── watcher-main.png
│   ├── watcher-webcam.png
│   ├── watcher-screen.png
│   ├── watcher-microphone.png
│   └── watcher-builder.png
│
└── releases/
    ├── watcher-client.exe
    └── watcher-client.bin
```

---

## Requirements

- Python 3.9 or newer.
- pip package manager.
- Webcam and microphone hardware for corresponding capture features.
- Network connectivity between the controller and authorized client.

### Dependencies

Install the required dependencies:

```bash
pip install -r requirements.txt
```

The project uses:

| Package | Purpose |
|---|---|
| `opencv-python` | Webcam capture and image processing. |
| `numpy` | Numerical and array operations. |
| `mss` | Screen capture. |
| `sounddevice` | Audio capture and playback. |
| `Pillow` | Controller graphical interface. |
| `flask` | HTTP communication mode. |

---

## Usage

### 1. Start the Controller

Run:

```bash
python server.py
```

The command-line builder guides you through the configuration process.

#### Configuration Steps

1. **Protocol Selection:** Select TCP or HTTP.
2. **Connection Configuration:** Enter the appropriate controller and client connection details.
3. **Configuration Review:** Review and confirm the selected settings.
4. **Client Generation:** Generate the corresponding client script.
5. **Optional Compilation:** Build a standalone executable using PyInstaller.

Once initialization is complete, the WATCHER graphical interface displays available authorized monitoring streams.

### 2. Start the Client

On the authorized monitored machine, run:

```bash
python reverse.py
```

The client connects to the configured controller and streams the available monitoring data.

---

## Communication Protocols

### TCP

WATCHER supports raw TCP socket communication.

Default ports:

| Stream | Port |
|---|---:|
| Webcam | `4445` |
| Screen | `4446` |
| Microphone | `4447` |

### HTTP

WATCHER also supports HTTP communication through Flask.

Default port:

| Service | Port |
|---|---:|
| HTTP Server | `8000` |

---

## Standalone Builds

WATCHER supports compiling the client into standalone executables using PyInstaller.

Supported output formats:

| Platform | Output |
|---|---|
| Windows | `.exe` |
| Linux | `.bin` |

Standalone builds reduce the need to install Python and project dependencies on the client machine.

**Build considerations:**

- Builds are platform-specific.
- Windows executables should be built on Windows.
- Linux binaries should be built on Linux.
- First execution may take longer because PyInstaller extracts bundled resources.

---

## Technical Stack

- **Language:** Python
- **Networking:** TCP Sockets / HTTP
- **HTTP Framework:** Flask
- **Computer Vision:** OpenCV
- **Screen Capture:** MSS
- **Audio:** SoundDevice
- **GUI:** Pillow-based interface
- **Executable Packaging:** PyInstaller

---

## Security and Responsible Use

WATCHER is intended exclusively for authorized monitoring, development, and security testing.

- Obtain informed permission before accessing another person's webcam, microphone, or screen.
- Make monitoring activity visible to the device user.
- Do not use WATCHER for covert surveillance or unauthorized access.
- Restrict network access to trusted devices.
- Do not expose monitoring services directly to the public internet without appropriate authentication and encryption.
- Stop monitoring when authorization is withdrawn.

**Important:** The project should not be considered a production-ready security or surveillance solution without additional authentication, transport encryption, and access-control mechanisms.

---

## Known Limitations

- Audio playback requires `sounddevice` to be available on the controller.
- Microphone waveform visualization may remain available when audio playback is unavailable.
- Standalone binaries are platform-specific.
- PyInstaller executables may experience slower initial startup due to extraction.

---

## Contributing

Contributions, bug reports, and feature suggestions are welcome.

When contributing:

1. Fork the repository.
2. Create a feature branch.
3. Implement and test your changes.
4. Submit a pull request describing your modifications.

---

## License

Add your preferred open-source license here.

---

<p align="center">
  **WATCHER**
  <br/>
  Monitor · Detect · Track · Protect
  <br/>
  <i>Built for authorized remote monitoring and security testing.</i>
</p>
