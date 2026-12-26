import json, re, html, pathlib

HERE = pathlib.Path(__file__).resolve().parent
rows, sec = [], None
for line in (HERE / "data.txt").read_text(encoding="utf-8").splitlines():
    if not line.strip():
        continue
    if line.startswith("#"):
        m = re.match(r"#(\d+) ([MF])(?: (.+))?$", line)
        sec = (int(m[1]), m[2], m[3] or "")
        continue
    bib, t, name = line.split(",", 2)
    h, mi, s = t.split(":")
    secs = round(int(h) * 3600 + int(mi) * 60 + float(s), 2)
    rows.append(dict(d=sec[0], g=sec[1], a=sec[2], b=int(bib), n=name, t=t if secs else "", s=secs))

# ---------- checks ----------
bibs = [r["b"] for r in rows]
expected = set(range(8001, 8047)) | set(range(15001, 15170)) | set(range(30001, 30091)) | set(range(50001, 50089))
assert len(bibs) == len(set(bibs)), "duplicate bib"
assert set(bibs) == expected, ("missing", sorted(expected - set(bibs)), "extra", sorted(set(bibs) - expected))
for r in rows:
    pref = r["b"] // 1000
    assert pref == r["d"] or (r["b"] == 15095 and r["d"] == 8), r
want = {(8, "M"): (13, 2), (8, "F"): (24, 2), (15, "M"): (89, 8), (15, "F"): (60, 4),
        (30, "M"): (55, 7), (30, "F"): (18, 4), (50, "M"): (71, 2), (50, "F"): (8, 1)}
for (d, g), (nf, nz) in want.items():
    main = [r for r in rows if r["d"] == d and r["g"] == g and not r["a"]]
    fin = [r["s"] for r in main if r["s"]]
    assert (len(fin), len(main) - len(fin)) == (nf, nz), (d, g, len(fin), len(main) - len(fin))
    assert fin == sorted(fin), ("order", d, g)

# positions: age-group entries merged into the distance list, sorted by time
DIST = [50, 30, 15, 8]
for d in DIST:
    fin = sorted([r for r in rows if r["d"] == d and r["s"]], key=lambda r: r["s"])
    cnt = {"M": 0, "F": 0}
    for i, r in enumerate(fin, 1):
        cnt[r["g"]] += 1
        r["p"], r["gp"] = i, cnt[r["g"]]

official = {(15, "F"): [15118, 15125, 15151], (15, "M"): [15116, 15010, 15039],
            (30, "F"): [30068, 30027, 30004], (30, "M"): [30059, 30078, 30006],
            (50, "F"): [50071, 50052, 50059], (50, "M"): [50065, 50072, 50058],
            (8, "F"): [8033, 8013, 8019], (8, "M"): [8034, 8015, 8030]}
for (d, g), top in official.items():
    got = [r["b"] for r in sorted([r for r in rows if r["d"] == d and r["g"] == g and r["s"]], key=lambda r: r["s"])[:3]]
    assert got == top, ("top3", d, g, got)

summary = {}
for d in DIST:
    f = sum(1 for r in rows if r["d"] == d and r["s"])
    n = sum(1 for r in rows if r["d"] == d and not r["s"])
    summary[d] = (f, n)
F = sum(v[0] for v in summary.values())
N = sum(v[1] for v in summary.values())
T = F + N
print("by distance", summary)
print("finishers", F, "no time", N, "total", T, "share", round(100 * F / T, 1))
print("by gender", {g: (sum(1 for r in rows if r["g"] == g and r["s"]), sum(1 for r in rows if r["g"] == g and not r["s"])) for g in "FM"})
print("age-group entries", sum(1 for r in rows if r["a"]))
for d in DIST:
    for g in "FM":
        w = min((r for r in rows if r["d"] == d and r["g"] == g and r["s"]), key=lambda r: r["s"])
        print("winner", d, g, w["n"], w["t"])

e = html.escape
big = max(f + n for f, n in summary.values())
field = []
for d in DIST:
    f, n = summary[d]
    share = 100 * f / (f + n)
    tip = f"{d} km: {f} finished ({share:.1f}%), {n} with no finish time ({100 - share:.1f}%)"
    field.append(
        f'<button type="button" class="frow" data-go="{d}" data-tip="{tip}" aria-label="{tip}. Show results.">'
        f'<span class="fd">{d} km</span>'
        f'<span class="track"><span class="bar" style="width:{100 * (f + n) / big:.2f}%">'
        f'<i class="seg fin" style="flex:{f} 1 0"></i><i class="seg non" style="flex:{n} 1 0"></i></span></span>'
        f'<span class="num">{f}</span><span class="num">{n}</span><span class="num sh">{share:.1f}%</span></button>')

flags = {15088: "Same name finished the 50 km (bib 50085). Possibly changed distance (inferred).",
         15167: "Same name finished the 50 km (bib 50088). Possibly changed distance (inferred)."}
dnf = []
for d in DIST:
    lst = sorted([r for r in rows if r["d"] == d and not r["s"]], key=lambda r: r["n"].lower())
    items = "".join(
        f'<li><span class="nm">{e(r["n"])}</span><span class="meta">Bib {r["b"]} · {r["g"]}</span>'
        + (f'<span class="flag">{e(flags[r["b"]])}</span>' if r["b"] in flags else "") + "</li>" for r in lst)
    dnf.append(f'<div class="dgroup"><h3>{d} km <span>{len(lst)}</span></h3><ul>{items}</ul></div>')

data = json.dumps([{k: r[k] for k in ("d", "g", "a", "b", "n", "t", "s")} | {"p": r.get("p", 0), "gp": r.get("gp", 0)} for r in rows],
                  ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")

page = (HERE / "template.html").read_text(encoding="utf-8")
for k, v in {"F": F, "N": N, "T": T, "SHARE": f"{100 * F / T:.1f}%", "FIELD": "".join(field), "DNF": "".join(dnf), "DATA": data}.items():
    page = page.replace("{{" + k + "}}", str(v))
assert "{{" not in page
wrapper = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
           '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
           '<style>:root{color-scheme:light}body{margin:0}[hidden]{display:none!important}</style>\n</head>\n<body>\n')
(HERE / "index.html").write_text(wrapper + page + "\n</body>\n</html>\n", encoding="utf-8")
print("written", len(page.encode()), "bytes")
