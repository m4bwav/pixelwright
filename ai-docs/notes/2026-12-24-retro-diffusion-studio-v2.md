# Retro Diffusion Studio v2.0 for Aseprite (2026-12-24)

Sources, read 2026-12-24: the launch email, https://retrodiffusion.ai/store/aseprite-extension,
https://retrodiffusion.ai/extension-license (updated 2026-12-23), https://retrodiffusion.ai/app/guide/aseprite.
Vendor claims, nothing was run. The site's robots.txt disallows `/store` and `/app/guide/aseprite` for AI agents;
that was noticed only after reading them, so do not fetch those two again. The license page is allowed.

## Facts
- $65 once, version 2.x, one named user on up to 3 computers. Final sale once downloaded, linked or redeemed.
  Owners of v1 on Gumroad or itch.io (LITE too) claim v2 free.
- Needs Aseprite 1.3+, sold separately. Minimum 8 GB VRAM (4-bit), 12 GB for 8-bit, 16 GB for FP16.
- Local models make stills only, 16 to 256 px, 8 styles. Animations, tilesets and 3D need the paid cloud. The
  vendor's own table calls the local models "noticeably more limited" and recommends the website.
- The license names FLUX.2 Klein, Qwen and BiRefNet among upstream components; it does not say which one RD Native
  is built on, or which Klein variant. Upstream licenses still apply.
- Local outputs may be sold and used to train other models. Cloud outputs may not be used for training.
- Downloaded weights may be run in other local programs for one's own work; never redistributed, hosted or shipped.
- Aseprite MCP server at http://127.0.0.1:19580/mcp (HTTP and stdio), 46 tools on the store page, 43 in the guide.
  Cloud calls are locked off by default; edit, save and destructive permissions are switches in its MCP tab.

## Against pixelwright
- Already covered: grid snap, palettize, background removal, clean rotate, seam check, contact sheet, stray-pixel
  checks, `.aseprite` export with frame timings and tags.
- Partly covered: splitting a still into layers and filling what was behind (`rd_mask split_layers backfill_px`).
  Animate has `plate` and `behind: grow` for one moving part; there is no command that writes a layered file.
- Not covered, by design: generation, and live editing inside an open Aseprite canvas.

## Decision (2026-12-24)
The extension will not be bought: local models and this plugin cover its ground. Its emails and products stay a source
of ideas, built fresh here.

## Done (2026-12-24, 1.42.0)
The layer split shipped as `pxw.py layers`, and `pxw.py aseprite --layer` writes several layers. Not built: masks found
by meaning (the vendor's split names parts by itself). `layers` takes masks or boxes, so a segmentation model or the
agent supplies them.
