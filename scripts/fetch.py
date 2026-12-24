"""tickers.json의 종목 일봉을 Yahoo Finance에서 받아 <out>/data/ 에 저장한다. 표준 라이브러리만 사용."""
import json, re, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

START = int(datetime(2000, 1, 1, tzinfo=timezone.utc).timestamp())


def parse(payload, now=None):
    res = payload["chart"]["result"][0]
    offset = res["meta"].get("gmtoffset", 0)
    q = res["indicators"]["quote"][0]
    rows = {}
    for t, o, h, l, c in zip(res["timestamp"], q["open"], q["high"], q["low"], q["close"]):
        if None in (o, h, l, c) or min(o, h, l, c) <= 0:
            continue
        day = datetime.fromtimestamp(t + offset, timezone.utc).strftime("%Y-%m-%d")
        rows[day] = [day, round(o, 2), round(h, 2), round(l, 2), round(c, 2)]
    # 아직 장이 끝나지 않은 날은 종가가 아니므로 뺀다
    end = res["meta"].get("currentTradingPeriod", {}).get("regular", {}).get("end")
    if end and (now or time.time()) < end:
        rows.pop(datetime.fromtimestamp(end + offset, timezone.utc).strftime("%Y-%m-%d"), None)
    # 최신 일봉 확인용 로그
    meta_t = res["meta"].get("regularMarketTime")
    print("  원본 끝부분:", list(zip(res["timestamp"][-3:], q["close"][-3:], q["open"][-3:])),
          "| 현재가", res["meta"].get("regularMarketPrice"), meta_t)
    return [rows[d] for d in sorted(rows)]


def fetch(symbol):
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(symbol)}"
           f"?period1={START}&period2={int(time.time())}&interval=1d")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return parse(json.load(r))
        except Exception:
            if attempt == 2:
                raise
            time.sleep(5 * (attempt + 1))


def main(out):
    data = Path(out) / "data"
    data.mkdir(parents=True, exist_ok=True)
    index, failed = [], []
    for item in json.loads(Path("tickers.json").read_text(encoding="utf-8")):
        symbol = item["symbol"]
        try:
            rows = fetch(symbol)
            if not rows:
                raise ValueError("빈 데이터")
        except Exception as e:
            failed.append(symbol)
            print(f"::warning::{symbol} 실패: {e}")
            continue
        file = re.sub(r"[^A-Za-z0-9.-]", "_", symbol) + ".json"
        (data / file).write_text(json.dumps(rows, separators=(",", ":")))
        index.append({**item, "file": file, "last": rows[-1][0]})
        print(f"{symbol}: {len(rows)}일 ({rows[0][0]} ~ {rows[-1][0]})")
    if not index:
        sys.exit("모든 종목 실패")
    (data / "index.json").write_text(json.dumps(index, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "_site")
