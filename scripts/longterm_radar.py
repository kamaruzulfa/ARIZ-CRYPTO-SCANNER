#!/usr/bin/env python3
"""Scheduled Long-Term Radar feed + transition alerts for ARIZ."""
import json, os, time, urllib.request, urllib.error, concurrent.futures
from pathlib import Path

ASSETS = [
("BTC","BTCUSDT","Core"),("ETH","ETHUSDT","Core"),("BNB","BNBUSDT","Core"),("SOL","SOLUSDT","Owned"),("XRP","XRPUSDT","Owned"),
("ADA","ADAUSDT","Owned"),("LINK","LINKUSDT","Owned/watch"),("TAO","TAOUSDT","Owned"),("SUI","SUIUSDT","Owned"),("FET","FETUSDT","Owned"),
("TIA","TIAUSDT","Owned/watch"),("PARTI","PARTIUSDT","Owned/watch"),("RENDER","RENDERUSDT","Watch"),("DOT","DOTUSDT","Watch"),("HBAR","HBARUSDT","Watch"),
("ARB","ARBUSDT","Watch"),("OP","OPUSDT","Watch"),("POL","POLUSDT","Watch"),("CGPT","CGPTUSDT","Watch"),("AVAX","AVAXUSDT","Research"),
("NEAR","NEARUSDT","Research"),("AAVE","AAVEUSDT","Research"),("UNI","UNIUSDT","Research"),("INJ","INJUSDT","Research"),("LTC","LTCUSDT","Research"),
("TRX","TRXUSDT","Research"),("ATOM","ATOMUSDT","Research"),("SEI","SEIUSDT","Research"),("JUP","JUPUSDT","Research"),("TON","TONUSDT","Research"),
("FIL","FILUSDT","Low-cap research"),("AR","ARUSDT","Low-cap research"),("AKT","AKTUSDT","Low-cap research"),("GRASS","GRASSUSDT","Low-cap research"),
("HNT","HNTUSDT","Low-cap research"),("AIOZ","AIOZUSDT","Low-cap research"),("ATH","ATHUSDT","Low-cap research"),("KAS","KASUSDT","Low-cap research"),
("DUSK","DUSKUSDT","Low-cap research"),("ZETA","ZETAUSDT","Low-cap research"),("CELR","CELRUSDT","Low-cap research"),
("PHA","PHAUSDT","Low-cap research"),("BIO","BIOUSDT","Low-cap research"),("CPOOL","CPOOLUSDT","Low-cap research"),
("DIMO","DIMOUSDT","Low-cap research"),("HONEY","HONEYUSDT","Low-cap research")
]
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"; DATA.mkdir(exist_ok=True)
FEED=DATA/"longterm-radar.json"; STATE=DATA/"longterm-alert-state.json"
TOPIC=os.environ.get("NTFY_TOPIC","")
def get_json(url, timeout=12):
    req=urllib.request.Request(url,headers={"User-Agent":"ARIZ-LongTerm-Radar/1.0"})
    with urllib.request.urlopen(req,timeout=timeout) as r: return json.loads(r.read().decode())
def candles(symbol, interval, limit):
    urls=[
      f"https://data-api.binance.vision/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}",
      f"https://api.mexc.com/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}"
    ]
    errors=[]
    for url in urls:
      try:
        data=get_json(url)
        if isinstance(data,list) and len(data)>=30 and isinstance(data[-1],list): return data
      except Exception as e: errors.append(str(e))
    raise RuntimeError(" / ".join(errors[-2:]) or "No candle source")
def pivots(rows, span, field):
    vals=[]
    for i in range(span,len(rows)-span):
      p=float(rows[i][field])
      if all((float(rows[j][field])>=p if field==3 else float(rows[j][field])<=p) for j in range(i-span,i+span+1) if j!=i): vals.append(p)
    return vals
def zone(vals, price, below):
    v=sorted([x for x in vals if (x<price if below else x>price)], reverse=below)
    if not v:return None
    seed=v[0]; group=[x for x in v if abs(x-seed)/seed<.012]
    return {"low":min(group),"high":max(group)}
def ema(vals, period):
    k=2/(period+1); out=vals[0]
    for x in vals[1:]: out=x*k+out*(1-k)
    return out
def analyse(asset):
    base,symbol,group=asset
    try:
      d=candles(symbol,"1d",220); w=candles(symbol,"1w",100)
      dc=d[:-1]; wc=w[:-1]
      if len(dc)<100 or len(wc)<25: raise RuntimeError("History insufficient")
      price=float(d[-1][4]); last=dc[-1]
      ds=zone(pivots(dc[-130:],3,3),price,True); dr=zone(pivots(dc[-130:],3,2),price,False)
      ws=zone(pivots(wc,2,3),price,True); wr=zone(pivots(wc,2,2),price,False)
      closes=[float(x[4]) for x in dc]
      p50=min(50,len(closes)-2); p200=min(200,max(p50+1,len(closes)-1))
      m50=ema(closes[-max(p50*4, p50):],p50); m200=ema(closes[-max(p200*4,p200):],p200)
      trend="UPTREND" if price>m50>m200 else "DOWNTREND" if price<m50<m200 else "MIXED"
      vols=sorted(float(x[7]) for x in dc[-30:]); med=vols[len(vols)//2] or 0
      vr=float(last[7])/med if med else 0
      supports=[z for z in (ds,ws) if z]
      nearest=min(supports,key=lambda z:abs(price-z["high"])) if supports else None
      dist=(price-nearest["high"])/price*100 if nearest else None
      near=dist is not None and 0<=dist<=1.5
      low,close,op=float(last[3]),float(last[4]),float(last[1])
      touched=next((z for z in supports if low<=z["high"]*1.005 and low>=z["low"]*.985),None)
      respected=bool(touched and close>touched["high"] and close>op and vr>=1.15)
      broken=bool((ws and price<ws["low"]*.995) or (ds and close<ds["low"]*.995))
      signal="NO BUY · SUPPORT BROKEN" if broken else "SUPPORT RESPECTED · BUY SETUP" if respected else "NEAR SUPPORT · WAIT CONFIRMATION" if near else "HOLD / MONITOR"
      trend_score=25 if trend=="UPTREND" else 13 if trend=="MIXED" else 0
      support_score=0 if broken else 25 if respected else 20 if near else 12 if price>m50 else 5
      volume_score=20 if vr>=2 else 16 if vr>=1.5 else 12 if vr>=1.15 else 6 if vr>=.8 else 0
      score=round((trend_score+support_score+volume_score)/70*100)
      return {"coin":base,"group":group,"price":price,"dailySupport":ds,"dailyResistance":dr,"weeklySupport":ws,"weeklyResistance":wr,"distancePct":dist,"dailyVolumeRatio":vr,"trend":trend,"signal":signal,"broken":broken,"near":near,"respected":respected,"score":score,"updated":int(time.time()),"source":"Binance/MEXC fallback"}
    except Exception as e: return {"coin":base,"group":group,"error":str(e)}
def notify(title, message, priority="default"):
    if not TOPIC:return
    req=urllib.request.Request("https://ntfy.sh/"+TOPIC,data=message.encode(),headers={"Title":title.encode(),"Priority":priority,"Tags":"chart_with_upwards_trend"})
    try:
      urllib.request.urlopen(req,timeout=12).read()
    except Exception as e: print("ntfy error:",e)
def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex: rows=list(ex.map(analyse,ASSETS))
    active=[x for x in rows if "error" not in x]
    active.sort(key=lambda x:x["score"],reverse=True)
    for i,x in enumerate(active[:3],1): x["rank"]=i
    old={}
    if STATE.exists():
      try: old=json.loads(STATE.read_text())
      except Exception: old={}
    events=[]
    for x in active:
      prev=old.get(x["coin"],{})
      for key,title,priority in [
        ("near","Hampir support","default"),("respected","Support dipertahankan","high"),("broken","Support pecah","urgent")]:
        if x.get(key) and not prev.get(key):
          events.append((title,x,priority))
    for title,x,priority in events:
      price=format(x["price"],".8g")
      notify("ARIZ Long-Term · "+title, f'{x["coin"]} · {title}\nHarga: {price}\nSignal: {x["signal"]}\nARIZ radar score: {x["score"]}/100\nSemak: https://kamaruzulfa.github.io/ARIZ-CRYPTO-SCANNER/')
    state={x["coin"]:{"near":x.get("near",False),"respected":x.get("respected",False),"broken":x.get("broken",False)} for x in active}
    FEED.write_text(json.dumps({"updated":int(time.time()),"totalAssets":len(ASSETS),"activeCount":len(active),"failed":[{"coin":x["coin"],"reason":x["error"]} for x in rows if "error" in x],"top":active[:3],"coins":active},ensure_ascii=False,indent=2))
    STATE.write_text(json.dumps(state,indent=2))
    print(f"Long-Term Radar: {len(active)}/{len(ASSETS)} active; {len(events)} new alerts")
if __name__=="__main__":main()
