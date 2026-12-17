"""Daily SMC buy-setup scan. Writes data.json for index.html."""
import csv, json, os, datetime as dt
import yfinance as yf


def symbols():
    if os.path.exists("ind_nifty500list.csv"):  # optional: NSE index list
        with open("ind_nifty500list.csv", encoding="utf-8-sig") as f:
            return [r["Symbol"].strip() for r in csv.DictReader(f)]
    with open("symbols.txt") as f:
        return f.read().split()


def scan(k):
    n = len(k)

    def swing(i, key, d):
        return all(d * (k[i][key] - k[i + j][key]) > 0 for j in (-2, -1, 1, 2))

    highs = [i for i in range(2, n - 2) if swing(i, "h", 1)]
    lows = [i for i in range(2, n - 2) if swing(i, "l", -1)]
    for i in range(n - 2, max(3, n - 15) - 1, -1):
        swept = [j for j in lows if j + 2 < i and i - j <= 40
                 and k[i]["l"] < k[j]["l"] and k[i]["c"] > k[j]["l"]]
        before = [j for j in highs if j + 2 < i]
        if not swept or not before:
            continue
        sj, sh, low, after = swept[-1], before[-1], k[i]["l"], k[i + 1:]
        if any(x["c"] < low for x in after):
            continue
        bos = next((i + 1 + b for b, x in enumerate(after) if x["c"] > k[sh]["h"]), None)
        if bos is None:
            continue
        fvg = None
        for j in range(i + 2, n):
            if k[j]["l"] > k[j - 2]["h"]:
                fvg = k[j]["l"]
        top = max(x["h"] for x in after)
        mid = (low + top) / 2
        use_fvg = fvg is not None and fvg <= mid
        entry = fvg if use_fvg else mid
        sl = low * 0.998
        target = max(x["h"] for x in k[-120:])
        rr = (target - entry) / (entry - sl)
        if rr < 2:
            return None
        last = k[-1]
        return dict(ready=last["l"] <= entry and last["c"] > sl, entry=entry, sl=sl,
                    target=target, rr=rr, close=last["c"], i=i, sj=sj, sh=sh,
                    bos=bos, useFvg=use_fvg)
    return None


def candles(df):
    df = df.dropna(subset=["Open", "High", "Low", "Close"])
    return [dict(d=ix.strftime("%Y-%m-%d"), o=round(float(r.Open), 2), h=round(float(r.High), 2),
                 l=round(float(r.Low), 2), c=round(float(r.Close), 2))
            for ix, r in df.iterrows()]


def main():
    syms = symbols()
    raw = yf.download([s + ".NS" for s in syms], period="9mo", interval="1d",
                      group_by="ticker", auto_adjust=True, progress=False, threads=True)
    data = {}
    for s in syms:
        try:
            k = candles(raw[s + ".NS"])
        except KeyError:
            continue
        if len(k) >= 30:
            data[s] = k
    # Fail loudly and keep the old data.json if the download mostly failed.
    if len(data) < len(syms) * 0.6:
        raise SystemExit(f"Only {len(data)}/{len(syms)} symbols downloaded")
    newest = max(k[-1]["d"] for k in data.values())
    hits = []
    for s, k in data.items():
        if k[-1]["d"] != newest:
            continue
        r = scan(k)
        if r:
            start = max(0, min(r["sj"], r["sh"], len(k) - 60) - 5)
            for key in ("i", "sj", "sh", "bos"):
                r[key] -= start
            hits.append(dict(sym=s, candles=k[start:], **r))
    hits.sort(key=lambda h: (not h["ready"], -h["rr"]))
    out = dict(date=newest, checked=len(data), total=len(syms),
               missing=[s for s in syms if s not in data],
               run=dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes"), hits=hits)
    with open("data.json", "w") as f:
        json.dump(out, f, separators=(",", ":"))
    print(f"{newest}: {len(hits)} setups from {len(data)} stocks")


if __name__ == "__main__":
    main()
