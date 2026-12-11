// ARIZ Long-Term Radar — Scriptable iPhone widget
// Paste this file into Scriptable, save as "ARIZ Long-Term Radar".
const FEED = "https://raw.githubusercontent.com/kamaruzulfa/ARIZ-CRYPTO-SCANNER/main/data/longterm-radar.json";
const SITE = "https://kamaruzulfa.github.io/ARIZ-CRYPTO-SCANNER/";
const req = new Request(FEED + "?t=" + Date.now());
req.timeoutInterval = 15;
let data;
try { data = await req.loadJSON(); } catch (e) { data = null; }
const w = new ListWidget();
w.backgroundColor = new Color("#101c2b");
w.setPadding(12, 13, 12, 13);
w.url = SITE;
const title = w.addText("ARIZ · LONG-TERM");
title.font = Font.boldSystemFont(12); title.textColor = new Color("#f2f6ff");
w.addSpacer(5);
if (!data || !data.top) {
  const t=w.addText("Menunggu data radar…"); t.textColor=new Color("#9aabc2"); t.font=Font.systemFont(11);
} else {
  const stamp = new Date(data.updated * 1000);
  const meta=w.addText(data.activeCount + "/" + data.totalAssets + " coin aktif · " + stamp.toLocaleTimeString([], {hour:"2-digit",minute:"2-digit"}));
  meta.font=Font.systemFont(9); meta.textColor=new Color("#91a3bc");
  w.addSpacer(5);
  for (let i=0;i<Math.min(3,data.top.length);i++) {
    const x=data.top[i], row=w.addStack(); row.centerAlignContent();
    const coin=row.addText((i+1)+". "+x.coin); coin.font=Font.boldSystemFont(12); coin.textColor=new Color("#f2f6ff");
    row.addSpacer();
    const score=row.addText(x.score+"/100"); score.font=Font.boldSystemFont(11); score.textColor=new Color("#a9c9ff");
    w.addSpacer(3);
    const sig=w.addText(x.signal); sig.font=Font.systemFont(9); sig.textColor=new Color(x.broken?"#ff8585":x.respected?"#70dfa8":"#a5b4c9");
    w.addSpacer(4);
  }
  const failed=data.failed?.length || 0;
  const foot=w.addText(failed ? failed+" coin tiada data candle" : "Semua data radar aktif");
  foot.font=Font.systemFont(8); foot.textColor=new Color("#91a3bc");
}
w.refreshAfterDate = new Date(Date.now()+30*60*1000);
Script.setWidget(w);
Script.complete();
