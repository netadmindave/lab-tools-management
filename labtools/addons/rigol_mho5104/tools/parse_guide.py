"""Re-generate the guide data:  python parse_guide.py <guide.pdf>  then  python gen_options.py
(needs pdfplumber; writes guide.json, then guide_options.json)."""

import json, re, pdfplumber
pdf = pdfplumber.open(__import__('sys').argv[1] if len(__import__('sys').argv) > 1 else 'MHODHO5000_ProgrammingGuide_EN.pdf')
SECTIONS = ("Syntax", "Description", "Parameter", "Remarks", "Return Format", "Example", "Related Command")
events = []                                     # (page, top, kind, payload)
for pn, p in enumerate(pdf.pages):
    if pn < 20:                                 # contents
        continue
    tables = p.find_tables()
    boxes = [t.bbox for t in tables]
    for t in tables:
        events.append((pn, t.bbox[1], "table", t.extract()))
    for ln in p.extract_text_lines(return_chars=True):
        top = ln["top"]
        if any(b[1] - 1 <= top <= b[3] + 1 and b[0] - 1 <= ln["x0"] <= b[2] for b in boxes):
            continue
        text = ln["text"].strip()
        if not text or text.startswith("Copyright") or text == "Command System" or re.fullmatch(r"\d{1,3}", text):
            continue
        font = ln["chars"][0]["fontname"]
        if "YaHei-Bold" in font and re.match(r"^(\d+(\.\d+)+\s+)?[:*]\S+$", text):
            kind = "head"
            text = text.split()[-1]
        elif "YaHei-Bold" in font and text in SECTIONS:
            kind = "sec"
        elif "Courier" in font and "Bold" in font:
            kind = "syntax"
        else:
            kind = "text"
        events.append((pn, top, kind, text))
events.sort(key=lambda e: (e[0], e[1]))
out, cur, sec = [], None, None
for pn, top, kind, pay in events:
    if kind == "head":
        cur = {"header": pay, "page": pn + 1, "set": [], "query": [], "desc": "", "params": [], "returns": "",
               "remarks": ""}
        out.append(cur); sec = None
        continue
    if cur is None:
        continue
    if kind == "sec":
        sec = pay
    elif kind == "syntax" and sec == "Syntax":
        (cur["query"] if pay.endswith("?") else cur["set"]).append(pay)
    elif kind == "table" and sec == "Parameter":
        for row in pay:
            if row and row[0] and row[0] != "Name" and len(row) >= 3:
                cur["params"].append({"name": row[0].strip(), "type": (row[1] or "").strip(),
                                      "range": " ".join((row[2] or "").split()),
                                      "default": " ".join((row[3] or "").split()) if len(row) > 3 else ""})
    elif kind == "text":
        key = {"Description": "desc", "Return Format": "returns", "Remarks": "remarks"}.get(sec)
        if key and len(cur[key]) < 600:
            cur[key] = (cur[key] + " " + pay).strip()
out = [e for e in out if e["set"] or e["query"]]
json.dump(out, open("guide.json", "w"), indent=1)
print(len(out), "commands;", sum(1 for e in out if e["set"] and e["query"]), "settable+queryable")
