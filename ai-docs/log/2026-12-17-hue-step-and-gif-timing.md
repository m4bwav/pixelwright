# 2026-12-17 hue step and GIF timing

- Built `tech` `hue_step`: each coloured palette entry is linked to its nearest darker neighbour within 60 degrees. On the private wallpaper corpus (108 sources), the median step was 6.2 and 6.8 degrees in the two halves, with about 15% of steps over 20. A fresh agent got the same held-out numbers. Released as 1.36.0. artwright 0.12.5 now names the usual step size.
- GIF timing: 109 animated pieces, a median of 80 ms a frame, and 87 of them with even timing. That matches pixelwright-animate's 12 fps default, so the verdict is a note.
- Gotcha: Python text-mode writes on Windows turn LF files into CRLF. artwright's check_skills fails on CRLF, so open files with newline set to LF.
- `pxw.py find --study` over the 168-file folder takes about 15 minutes, so run it in the background.
