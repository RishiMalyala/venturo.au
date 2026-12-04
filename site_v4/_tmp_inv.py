import json, os, glob
ROOT = "/scratch/xf70/rm1943"
V = "/scratch/xf70/rm1943/RishiPredicts/venturo_site"
man = json.load(open(V + "/site_v4/research/img/manifest.json"))
used = set()
for v in man.values():
    if "from" in v:
        used.add(v["from"])
for proj in ["Multi_GPU_ConfidenceInterval", "Building_Level_Forecasts", "GPI_DSSM_SequenceLength", "GPI_DSSM_Adv_Weather", "Adv_Weather_Energy"]:
    pngs = [p for p in glob.glob(ROOT + "/" + proj + "/**/*.png", recursive=True) if "smoke" not in p and "graphify" not in p]
    free = []
    for p in pngs:
        rel = os.path.relpath(p, ROOT)
        if rel not in used and os.path.getsize(p) < 2.5e6:
            free.append(rel)
    print("\n### " + proj + ": " + str(len(pngs)) + " pngs, " + str(len(free)) + " unused+small")
    for p in sorted(free)[:45]:
        print("  " + p + "  " + str(os.path.getsize(ROOT + "/" + p) // 1024) + "KB")
