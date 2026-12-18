# Distribution license manifest

Farahat source and application artwork follow the repository LICENSE (MIT). The temporary desktop icon depicts a pattern outline and measuring ticks. Chromium, Chrome and Edge are supplied by the operating system or browser vendor. The bundle does not redistribute a browser.

| Component | License |
|---|---|
| CPython 3.12 runtime | Python Software Foundation License and bundled notices |
| PyInstaller 6.19.0 | GPL-2.0-or-later with bootloader distribution exception |
| Tcl/Tk 8.6 | Tcl/Tk permissive license |
| OpenCV | Apache-2.0, with wheel notices for bundled libraries |
| NumPy | BSD-3-Clause, with bundled numerical library notices |
| Shapely and GEOS | BSD-3-Clause and LGPL-2.1 respectively |
| ezdxf, fonttools, qrcode, pyparsing, typing-extensions | MIT |
| Flask, Jinja2, Werkzeug, MarkupSafe, Click, ItsDangerous, Blinker | BSD-3-Clause |
| Pillow | HPND |
| Waitress | ZPL-2.1 |
| Charset Normalizer | MIT |
| ReportLab | BSD-3-Clause |
| Colorama (Windows) | BSD-3-Clause |
| Inno Setup 6 | Inno Setup License |
| Linux package tools | System build tools, licence notices in the build environment |

See requirements.txt for exact runtime pins and requirements-build.txt for build pins. The freeze script copies wheel metadata and license files into the installed licenses directory. Linux system-library notices may be found under /usr/share/doc in the build environment.
