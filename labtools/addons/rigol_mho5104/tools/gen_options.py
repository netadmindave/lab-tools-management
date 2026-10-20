"""guide.json → guide_options.json: one entry per settable+queryable setting (expanded per channel etc.)."""
import json, re
G = json.load(open("guide.json"))
INDEX_MAX = {"CHANnel": 4, "MATH": 4, "BUS": 4, "REFerence": 10, "SOURce": 2, "OUTPut": 2, "MASK": 1}
SKIP_GROUPS = {"SAVE", "LOAD", "LAN", "QUICk"}                 # file / network administration: not settings
UNSAFE = re.compile(r"RESet|FACTory|UPGRade|ERASe|DELete|FORMat|SECure|PASSword|AUTH|REBoot|POWeroff", re.I)
SAFE_ACTIONS = {":AUToset", ":CLEar", ":RUN", ":STOP", ":SINGle", ":TFORce", ":TRIGger:FORCe", ":MEASure:CLEar",
                ":MEASure:STATistic:RESet", ":DISPlay:CLEar", ":CURSor:MANual:CAX", ":COUNter:TOTalize:CLEar"}
ACRONYMS = {"FFT", "SPI", "IIS", "I2C", "CAN", "LIN", "UART", "RS232", "ARINC", "DVM", "LA", "AWG", "PWM", "RMS",
            "IIC", "SENT", "USB", "LAN", "ID", "CRC", "DC", "AC", "RF"}
def nice(node):                       # "COUPling" -> "Coupling", "FFT" stays "FFT"
    n = re.sub(r"<\w+>", "", node)
    return n.upper() if n.upper() in ACRONYMS else n.capitalize()
def choices(rng):
    r = rng.replace(" ", "")
    if re.fullmatch(r"\{\{1\|ON\}\|\{0\|OFF\}\}", r) or r in ("{{1|ON}|{0|OFF}}", "{ON|OFF}", "{1|ON|0|OFF}"):
        return "bool", None
    m = re.fullmatch(r"\{(.+)\}", r)
    if not m: return None, None
    vals = [v for v in m.group(1).split("|") if v and not re.fullmatch(r"CHANnel[5-8]", v)]   # MHO5104: 4 channels
    if any(c in "{}[]" for v in vals for c in v) or len(vals) < 2: return None, None
    return "choice", vals
def numrange(rng):
    m = re.fullmatch(r"\[\s*([-+]?[\d.]+(?:e[-+]?\d+)?)\s*,\s*([-+]?[\d.]+(?:e[-+]?\d+)?)\s*\]", rng.replace(" ", ""), re.I)
    return (float(m.group(1)), float(m.group(2))) if m else (None, None)
out, seen = [], set()
for e in G:
    h = e["header"]
    if not (e["set"] and e["query"]) or not h.startswith(":"): continue
    top = re.sub(r"<\w+>|\[.*", "", h.split(":")[1])
    if top in SKIP_GROUPS or UNSAFE.search(h): continue
    idx = re.findall(r"<(\w+)>", h)
    vparams = [p for p in e["params"] if p["name"].strip("<>") not in idx]
    if len(vparams) != 1 or len(idx) > 1: continue
    p = vparams[0]; t = p["type"].lower()
    kind, vals, lo, hi = None, None, None, None
    if t.startswith("discrete"):
        kind, vals = choices(p["range"])
    elif t.startswith("bool"):
        kind = "bool"
    elif t.startswith(("real", "integer")):
        kind = "int" if t.startswith("integer") else "number"
        lo, hi = numrange(p["range"])
    elif "string" in t:
        kind = "text"
    if not kind: continue
    um = re.search(r"default unit is (\w+)", e["desc"]); unit = um.group(1) if um else ""
    unit = {"V": "V", "s": "s", "Hz": "Hz", "dB": "dB", "A": "A", "W": "W", "div": "", "pts": ""}.get(unit, "")
    nodes = h.split(":")[1:]
    instances = [None]
    if idx:
        base = re.sub(r"<\w+>", "", nodes[0])
        n_max = INDEX_MAX.get(base, 4)
        instances = list(range(1, n_max + 1))
    for n in instances:
        cmd = h.replace(f"<{idx[0]}>", str(n)) if idx else h
        if cmd in seen: continue
        seen.add(cmd)
        first = re.sub(r"<\w+>", "", nodes[0])
        group = (f"{nice(first)} {n}" if n else nice(first)) + ("" if len(nodes) <= 2 else " · " + " · ".join(nice(x) for x in nodes[1:-1]))
        key = re.sub(r"[^a-z0-9]+", "_", cmd.lower()).strip("_")
        out.append({"key": key, "label": nice(nodes[-1]), "group": group, "kind": kind, "get": cmd + "?",
                    "set": cmd + " {v}", "choices": vals, "lo": lo, "hi": hi, "unit": unit,
                    "tip": f"{e['desc']} (guide p. {e['page']})"[:400], "default": p["default"]})
for e in G:
    if e["header"] in SAFE_ACTIONS and e["set"] and not e["params"]:
        out.append({"key": "do_" + re.sub(r"[^a-z0-9]+", "_", e["header"].lower()).strip("_"),
                    "label": nice(e["header"].split(":")[-1]), "group": "Actions", "kind": "action",
                    "set": e["header"], "tip": e["desc"][:300]})
json.dump(out, open("guide_options.json", "w"), indent=0)
import collections
c = collections.Counter(o["group"].split(" · ")[0] for o in out)
print(len(out), "options;", collections.Counter(o["kind"] for o in out))
print(sorted(c.items(), key=lambda x: -x[1])[:40])
