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
