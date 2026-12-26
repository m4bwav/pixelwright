"""Generated interface sheets: draws a layout of 16 parts, has a local edit model restyle it, and reads the grid of every sheet and
of every part alone. Needs SciPy.

    python ai-docs/notes/2026-12-26-interface-sheet-grids.py draw <ComfyUI server> <folder> [odd]
    python ai-docs/notes/2026-12-26-interface-sheet-grids.py read <pxw.py> <folder>

draw  needs FLUX.2 Klein 4B (distilled) on the server; three looks, three seeds each; `odd` shifts the boxes off the 4 px raster, with
      thinner outlines and two seeds"""
import importlib.util, json, sys, time, urllib.request, uuid
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw


def draw(HOST, OUT, ODD):
    HOST = HOST.rstrip("/")
    OUT.mkdir(exist_ok=True)
    P = {"panel": (8,8,96,80), "b1": (116,8,72,20), "b2": (116,36,72,20), "b3": (116,64,72,20), "bar": (8,100,96,12), "chk1": (116,96,16,16),
         "chk2": (140,96,16,16), "slot": (164,92,24,24), "tab": (8,124,56,20), "i1": (204,8,32,32), "i2": (204,48,32,32), "i3": (204,88,32,32),
         "i4": (204,128,32,32), "i5": (76,124,32,32), "i6": (124,128,32,32)}
    G = {"b1": (150,150,150), "b2": (200,200,200), "b3": (95,95,95), "bar": (90,90,90)}
    im = Image.new("RGB", (256,192), (255,0,255)); d = ImageDraw.Draw(im)
    for n_, (k, (x, y, w, h)) in enumerate(P.items()):
        if ODD:
            x, y, w, h = x + (n_ * 5) % 7 - 3, y + (n_ * 3) % 7 - 3, w - n_ % 3, h - n_ % 2
        c = G.get(k, (150,150,150)); box = [x,y,x+w-1,y+h-1]
        if k[0] == "i":
            n = int(k[1]); f = [(230,190,60),(200,50,60),(60,120,210),(90,170,80),(170,90,200),(220,120,50)][n-1]
            [d.ellipse, d.rectangle, d.ellipse, d.rectangle, d.ellipse, d.rectangle][n-1](box, fill=f, outline=(30,30,30), width=2 - ODD)
        else:
            d.rectangle(box, fill=c, outline=(30,30,30), width=2 - ODD)
            if k == "chk2": d.line([x+4,y+8,x+7,y+11,x+12,y+4], fill=(30,30,30), width=2)
    im.save(OUT/"layout.png"); im.resize((1024,768), Image.NEAREST).save(OUT/"layout4.png")
    def post(path, data, ct="application/json"):
        return json.load(urllib.request.urlopen(urllib.request.Request(HOST+path, data=data, headers={"Content-Type": ct}), timeout=60))
    b = uuid.uuid4().hex; raw = (OUT/"layout4.png").read_bytes()
    up = post("/upload/image", (f'--{b}\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n--{b}\r\nContent-Disposition: form-data; name="image"; filename="kit_layout4.png"\r\nContent-Type: image/png\r\n\r\n').encode()+raw+f"\r\n--{b}--\r\n".encode(), f"multipart/form-data; boundary={b}")
    SK = {"oak": "carved oak wood with iron nails, fantasy game", "scifi": "dark metal with cyan glowing lines, science fiction game", "candy": "glossy pink and mint candy, cheerful game"}
    jobs = {}
    for s, look in SK.items():
        for seed in ((4, 5) if ODD else (1, 2, 3)):
            t = f"Restyle this game user interface sheet as pixel art with large square pixels, {look}. Keep every box and icon at exactly the same place and size, keep the plain magenta background. Icons: gold coin, red potion, blue gem, green book, purple orb, orange chest. Crisp pixel art, limited palette, no text."
            g = {"1": {"class_type":"UNETLoader","inputs":{"unet_name":"flux-2-klein-4b.safetensors","weight_dtype":"default"}},
             "2": {"class_type":"CLIPLoader","inputs":{"clip_name":"qwen_3_4b.safetensors","type":"flux2"}}, "3": {"class_type":"VAELoader","inputs":{"vae_name":"flux2-vae.safetensors"}},
             "4": {"class_type":"CLIPTextEncode","inputs":{"text":t,"clip":["2",0]}}, "5": {"class_type":"ConditioningZeroOut","inputs":{"conditioning":["4",0]}},
             "6": {"class_type":"LoadImage","inputs":{"image":up["name"]}}, "7": {"class_type":"VAEEncode","inputs":{"pixels":["6",0],"vae":["3",0]}},
             "8": {"class_type":"ReferenceLatent","inputs":{"conditioning":["4",0],"latent":["7",0]}}, "9": {"class_type":"ReferenceLatent","inputs":{"conditioning":["5",0],"latent":["7",0]}},
             "10": {"class_type":"CFGGuider","inputs":{"model":["1",0],"positive":["8",0],"negative":["9",0],"cfg":1.0}}, "11": {"class_type":"KSamplerSelect","inputs":{"sampler_name":"euler"}},
             "12": {"class_type":"Flux2Scheduler","inputs":{"steps":4,"width":1024,"height":768}}, "13": {"class_type":"EmptyFlux2LatentImage","inputs":{"width":1024,"height":768,"batch_size":1}},
             "14": {"class_type":"RandomNoise","inputs":{"noise_seed":seed}}, "15": {"class_type":"SamplerCustomAdvanced","inputs":{"noise":["14",0],"guider":["10",0],"sampler":["11",0],"sigmas":["12",0],"latent_image":["13",0]}},
             "16": {"class_type":"VAEDecode","inputs":{"samples":["15",0],"vae":["3",0]}}, "17": {"class_type":"SaveImage","inputs":{"images":["16",0],"filename_prefix":"kit"}}}
            jobs[post("/prompt", json.dumps({"prompt":g}).encode())["prompt_id"]] = f"{s}{seed}"
    t0 = time.time()
    while jobs and time.time()-t0 < 3000:
        time.sleep(5)
        for pid, n in list(jobs.items()):
            h = json.load(urllib.request.urlopen(f"{HOST}/history/{pid}", timeout=60)).get(pid)
            if not h: continue
            im = [i for o in h["outputs"].values() for i in o.get("images", [])]
            if im:
                (OUT/f"{n}.png").write_bytes(urllib.request.urlopen(f"{HOST}/view?filename={im[0]['filename']}&subfolder={im[0]['subfolder']}&type=output", timeout=60).read()); print(n, round(time.time()-t0), flush=True)
            else: print(n, "failed", str(h["status"])[:500], flush=True)
            del jobs[pid]


def read(pxw, folder):
    from scipy import ndimage
    spec = importlib.util.spec_from_file_location("pxw", pxw)
    X = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(X)
    for f in sorted(folder.glob("*[0-9].png")):
        if f.stem.startswith("layout"):
            continue
        a = np.array(Image.open(f).convert("RGBA"))
        c = a[..., :3].astype(int)
        ground = np.median(c[-30:, :200].reshape(-1, 3), axis=0)
        parts = ndimage.label(ndimage.binary_dilation(np.abs(c - ground).sum(2) > 150, iterations=3))[0]
        whole = X.snap_auto(a)[1]
        alone = [X.snap_auto(a[s])[1]["scale"] for s in ndimage.find_objects(parts) if min(p.stop - p.start for p in s) >= 50]
        print(f.stem, "whole", whole["scale"], whole.get("pitch_source"), "parts", [[round(float(v), 1) for v in s] for s in alone])


if __name__ == "__main__":
    if sys.argv[1] == "draw":
        draw(sys.argv[2], Path(sys.argv[3]), int("odd" in sys.argv[4:]))
    else:
        read(sys.argv[2], Path(sys.argv[3]))
