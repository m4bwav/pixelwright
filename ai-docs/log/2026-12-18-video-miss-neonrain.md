# 2026-12-18: videos missed, neonrain

- The 2026-12-17 sort and harvest never read videos: all three detectors (photowright `pixelart`, pxfind, artwright `pixel`) take image extensions only. 22 mp4s in the folder; by eye 6 are pixel art, now moved into the pixel-art folder (appended to `moves` in its manifest, so `--undo` covers them). The detector scores videos low (codec blur), so they are listed for a look by eye.
- The manifest's `returned_2026_12_17` list is gone: `phw pixelart --apply` rewrites the file with only `threshold` and `moves`. Keep extra notes outside that file.
- One GIF's multicolour rain into colour pools was closed earlier as "covered by `rain`". Built `pxw.py neonrain` (1.39.0, adopt-partly). Left: the real pool is denser under the object and smears the glow sideways; rain uses 32 colours vs the piece's 62.
- Shipped: pixelwright 1.39.0 (#172), photowright 0.33.0 (#94), harvestwright 0.56.0 (#223: `hw.py coverage`, weak covered-by skip lint; L-091, L-092).
