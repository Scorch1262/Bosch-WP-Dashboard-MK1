"""Weboberfläche (eine Seite, eingebettet). Design wie die übrigen Dashboards:
dunkel, Raster-Hintergrund, Amber/Teal-Akzente, Mono-Schrift für Werte."""

PAGE = r"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="__TITLE__">
<meta name="theme-color" content="#0b0e11">
<title>__TITLE__</title>
<link rel="manifest" href="manifest.json">
<link rel="apple-touch-icon" href="icon-180.png">
<link rel="icon" type="image/png" href="icon-180.png">
<style>
:root{
  --bg:#0b0e11;--bg2:#11161b;--panel:#151b21;--panel2:#1b232b;--line:#26313b;--line2:#33414d;
  --txt:#d9e1e8;--dim:#8796a3;--mute:#5d6b77;
  --amber:#f5a524;--amber2:#ffc463;--teal:#2dd4bf;--teal2:#5eead4;
  --red:#f26d6d;--green:#4ade80;--blue:#60a5fa;--violet:#a78bfa;
  --mono:ui-monospace,"SF Mono","Cascadia Mono",Consolas,"Roboto Mono",monospace;
  --sans:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
}
*{box-sizing:border-box}
html,body{margin:0;background:var(--bg);color:var(--txt);font-family:var(--sans);font-size:14px}
body{background-image:linear-gradient(rgba(45,212,191,.025) 1px,transparent 1px),
  linear-gradient(90deg,rgba(45,212,191,.025) 1px,transparent 1px);background-size:32px 32px;min-height:100vh}
a{color:var(--teal);text-decoration:none}
button,input,select{font:inherit;color:var(--txt)}
.top{position:sticky;top:0;z-index:20;display:flex;align-items:center;gap:14px;padding:12px 20px;
  padding-top:max(12px,env(safe-area-inset-top));
  background:rgba(11,14,17,.92);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);border-bottom:1px solid var(--line);flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:12px;min-width:0}
.logo{width:28px;height:28px;border:1.5px solid var(--amber);display:grid;place-items:center;transform:rotate(45deg);flex:none}
.logo i{width:9px;height:9px;background:var(--amber);display:block}
.brand h1{margin:0;font-size:14px;letter-spacing:.18em;text-transform:uppercase;font-weight:600}
.brand .sub{font-family:var(--mono);font-size:11px;color:var(--dim);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:56vw}
.ver{font-family:var(--mono);font-size:10px;color:var(--amber);border:1px solid rgba(245,165,36,.4);padding:2px 6px;letter-spacing:.08em}
.spacer{flex:1}
.chips{display:flex;gap:8px;flex-wrap:wrap}
.chip{display:flex;align-items:center;gap:7px;font-family:var(--mono);font-size:11px;color:var(--dim);
  border:1px solid var(--line);background:var(--bg2);padding:5px 9px;text-transform:uppercase;letter-spacing:.08em}
.dot{width:7px;height:7px;border-radius:50%;background:var(--mute)}
.dot.ok{background:var(--green);box-shadow:0 0 8px rgba(74,222,128,.6)}
.dot.err{background:var(--red);box-shadow:0 0 8px rgba(242,109,109,.6)}
.dot.warn{background:var(--amber);box-shadow:0 0 8px rgba(245,165,36,.6)}
.dot.off{background:var(--mute)}
.tabs{display:flex;gap:2px}
.tab{background:transparent;border:1px solid transparent;border-bottom:2px solid transparent;color:var(--dim);
  padding:7px 12px;cursor:pointer;font-size:12px;letter-spacing:.12em;text-transform:uppercase}
.tab:hover{color:var(--txt)}
.tab.on{color:var(--amber);border-bottom-color:var(--amber)}
main{padding:18px 20px 40px;max-width:1500px;margin:0 auto}
.view{display:none}.view.on{display:block}
.grid{display:grid;gap:14px}
.kpis{grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}
.panel{background:var(--panel);border:1px solid var(--line);position:relative;min-width:0}
.panel::before{content:"";position:absolute;left:-1px;top:-1px;width:10px;height:10px;border-left:2px solid var(--amber);border-top:2px solid var(--amber)}
.ph{display:flex;align-items:center;gap:10px;padding:10px 14px;border-bottom:1px solid var(--line);
  font-size:11px;letter-spacing:.16em;text-transform:uppercase;color:var(--dim);flex-wrap:wrap}
.ph b{color:var(--txt);font-weight:600}
.ph .r{margin-left:auto;font-family:var(--mono);letter-spacing:.04em;text-transform:none}
.pb{padding:14px}
.kpi{padding:12px 14px}
.kpi .l{font-size:10.5px;letter-spacing:.16em;text-transform:uppercase;color:var(--dim);display:flex;align-items:center;gap:7px}
.kpi .l i{width:8px;height:8px;display:inline-block;flex:none}
.kpi .v{font-family:var(--mono);font-size:25px;margin-top:6px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.kpi .v small{font-size:13px;color:var(--dim);margin-left:4px}
.kpi .s{font-family:var(--mono);font-size:11px;color:var(--dim);margin-top:4px;min-height:14px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.main2{grid-template-columns:minmax(0,1.45fr) minmax(0,1fr);margin-top:14px}
.cols3{grid-template-columns:repeat(auto-fit,minmax(300px,1fr));margin-top:14px;align-items:start}
@media (max-width:1000px){.main2{grid-template-columns:1fr}}
.schema{display:flex;flex-direction:column}.schema .pb{flex:1;display:flex;align-items:center}
.schema svg{width:100%;height:auto;display:block}
.kv.wrap dd{white-space:normal;text-align:right}
.box{fill:#11161b;stroke:#33414d;stroke-width:1.2}
.box.act{stroke:#f5a524}
.bt{font-family:ui-monospace,Consolas,monospace;font-size:9px;fill:#8796a3;letter-spacing:.14em}
.bv{font-family:ui-monospace,Consolas,monospace;font-size:12px;fill:#d9e1e8}
.bs{font-family:ui-monospace,Consolas,monospace;font-size:9.5px;fill:#5d6b77}
.pipe{stroke:#26313b;stroke-width:5;fill:none;stroke-linecap:round}
.fl{stroke-width:2.5;fill:none;stroke-dasharray:6 9;animation:dash 1.1s linear infinite;opacity:0;stroke-linecap:round}
.fl.on{opacity:1}.fl.rev{animation-direction:reverse}
@keyframes dash{to{stroke-dashoffset:-30}}
.glow{opacity:.15;transition:opacity .4s}.glow.on{opacity:1}
.kv{display:grid;grid-template-columns:auto 1fr;gap:6px 14px;font-size:12.5px;align-items:baseline}
.kv dt{color:var(--dim);min-width:0}
.kv dd{margin:0;font-family:var(--mono);text-align:right;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;line-height:1.75}
.kv dt.sec{grid-column:1/3;color:var(--mute);font-size:10px;letter-spacing:.16em;text-transform:uppercase;margin-top:6px;border-bottom:1px solid var(--line);padding-bottom:3px}
.tbl{width:100%;border-collapse:collapse;font-size:12.5px}
.tbl th{font-size:10px;letter-spacing:.14em;text-transform:uppercase;color:var(--mute);font-weight:500;text-align:right;padding:6px 8px;border-bottom:1px solid var(--line)}
.tbl th:first-child,.tbl td:first-child{text-align:left}
.tbl td{padding:7px 8px;border-bottom:1px solid rgba(38,49,59,.6);font-family:var(--mono);text-align:right;white-space:nowrap}
.tbl td.t{font-family:var(--sans);color:var(--dim);white-space:normal}
.tbl tr.grp td{font-family:var(--sans);color:var(--amber);font-size:10.5px;letter-spacing:.16em;text-transform:uppercase;padding-top:14px;border-bottom:1px solid var(--line2)}
.badge{font-family:var(--mono);font-size:11px;padding:2px 7px;border:1px solid var(--line2);color:var(--dim);white-space:nowrap}
.badge.ok{color:var(--green);border-color:rgba(74,222,128,.35)}
.badge.warn{color:var(--amber);border-color:rgba(245,165,36,.4)}
.badge.err{color:var(--red);border-color:rgba(242,109,109,.4)}
.badge.info{color:var(--blue);border-color:rgba(96,165,250,.4)}
.chartwrap{position:relative;height:300px}
canvas{display:block;width:100%;height:100%}
.rng{display:flex;gap:4px;margin-left:auto;flex-wrap:wrap}
.rng button,.btn{background:var(--bg2);border:1px solid var(--line2);color:var(--dim);padding:5px 10px;cursor:pointer;
  font-family:var(--mono);font-size:11px;letter-spacing:.06em}
.rng button.on{color:var(--amber);border-color:var(--amber)}
.btn:hover,.rng button:hover{color:var(--txt);border-color:var(--dim)}
.btn.pri{color:#111;background:var(--amber);border-color:var(--amber);font-weight:600}
.btn.pri:hover{background:var(--amber2)}
.btn.dng{color:var(--red);border-color:rgba(242,109,109,.4)}
.btn:disabled{opacity:.5;cursor:default}
.legend{display:flex;gap:14px;flex-wrap:wrap;font-family:var(--mono);font-size:11px;color:var(--dim);padding:8px 14px 10px}
.legend span{cursor:pointer;user-select:none}
.legend span.aus{opacity:.35;text-decoration:line-through}
.legend i{display:inline-block;width:12px;height:3px;margin-right:6px;vertical-align:middle}
.tip{position:absolute;pointer-events:none;background:rgba(11,14,17,.95);border:1px solid var(--line2);padding:8px 10px;
  font-family:var(--mono);font-size:11px;display:none;white-space:nowrap;z-index:5}
.form{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px 16px}
.f label{display:block;font-size:10.5px;letter-spacing:.14em;text-transform:uppercase;color:var(--dim);margin-bottom:5px}
.f input[type=text],.f input[type=number],.f input[type=password]{width:100%;background:var(--bg2);border:1px solid var(--line2);
  padding:8px 10px;font-family:var(--mono);font-size:13px;outline:none;border-radius:0}
.f input:focus{border-color:var(--teal)}
.f .h{font-size:11px;color:var(--mute);margin-top:4px}
.chk{display:flex;align-items:center;gap:8px;font-size:13px;cursor:pointer;margin-top:22px;text-transform:none!important;letter-spacing:0!important;color:var(--txt)!important}
.chk input{accent-color:var(--amber);width:16px;height:16px}
.acts{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-top:16px}
.msg{font-family:var(--mono);font-size:12px;color:var(--dim)}
.msg.ok{color:var(--green)}.msg.err{color:var(--red)}
.log{font-family:var(--mono);font-size:11.5px;color:var(--dim);max-height:260px;overflow:auto;white-space:pre-wrap;line-height:1.55}
.search{background:var(--bg2);border:1px solid var(--line2);padding:6px 10px;font-family:var(--mono);font-size:12px;width:220px;outline:none}
.topic{color:var(--teal);font-size:11.5px}
.werkzeug{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.werkzeug select.search{width:auto;cursor:pointer}
.tbl th.mq,.tbl td.mq{width:34px;text-align:center;padding-left:4px;padding-right:4px}
.tbl td.mq input{accent-color:var(--amber);width:16px;height:16px;cursor:pointer;vertical-align:middle;margin:0}
.tbl td.mq input:disabled{cursor:not-allowed;opacity:.4}
.tbl tr.aus td.topic{color:var(--mute);text-decoration:line-through}
.tbl tr.aus td.t{opacity:.6}
.tbl tr.grp td.mq{border-bottom:1px solid var(--line2)}
#allTbl td.t,#allTbl th.l,#allTbl tr.grp td{text-align:left}
.tbl tr.grp .cnt{color:var(--mute);letter-spacing:.04em;margin-left:6px;font-family:var(--mono);text-transform:none}
.pfad{color:var(--mute);font-size:11px}
.empty{color:var(--mute);font-family:var(--mono);font-size:12px;padding:6px 0}
.banner{border:1px solid rgba(242,109,109,.4);background:rgba(242,109,109,.07);color:var(--red);padding:10px 14px;
  font-family:var(--mono);font-size:12px;margin-bottom:14px;display:none}
.banner.info{border-color:rgba(245,165,36,.4);background:rgba(245,165,36,.06);color:var(--amber)}
.banner a{color:inherit;text-decoration:underline;cursor:pointer}
.prog{height:3px;background:var(--bg2);margin-top:8px;position:relative;overflow:hidden}
.prog i{position:absolute;left:0;top:0;bottom:0;background:var(--amber);transition:width .4s}
.steps{margin:0 0 12px;padding-left:20px;color:var(--dim);font-size:13px;line-height:1.7}
.steps b{color:var(--txt)}
.key{display:inline-block;font-family:var(--mono);font-size:11px;border:1px solid var(--line2);padding:0 6px;color:var(--teal)}
.sub2{border-top:1px solid var(--line);margin-top:16px;padding-top:14px}
.sub2 h3{margin:0 0 10px;font-size:11px;letter-spacing:.16em;text-transform:uppercase;color:var(--dim);font-weight:600}
.found button{display:block;margin-top:6px}
.note{font-size:12px;color:var(--mute);margin-top:8px;line-height:1.5}
@media (min-width:760px){.span2{grid-column:span 2}}
@media (max-width:600px){
  .top{padding:10px 12px}.brand h1{font-size:12px;letter-spacing:.12em}
  main{padding:12px 10px 30px}
  .kpis{grid-template-columns:1fr 1fr;gap:10px}
  .kpi .v{font-size:20px}
  .tabs{width:100%}.tab{flex:1;padding:8px 2px;font-size:11px;letter-spacing:.06em}
  .chartwrap{height:240px}
  .search{width:100%}
  .brand .sub{max-width:70vw}
}
</style>
</head>
<body>
<header class="top">
  <div class="brand">
    <div class="logo"><i></i></div>
    <div style="min-width:0">
      <h1 id="title">__TITLE__</h1>
      <div class="sub" id="sub">Bosch Wärmepumpe · warte auf Daten …</div>
    </div>
    <span class="ver">v__VERSION__</span>
  </div>
  <div class="spacer"></div>
  <div class="chips">
    <div class="chip"><span class="dot" id="dGw"></span>Gateway</div>
    <div class="chip"><span class="dot" id="dMq"></span>MQTT</div>
  </div>
  <nav class="tabs">
    <button class="tab on" data-v="ov">Übersicht</button>
    <button class="tab" data-v="en">Energie</button>
    <button class="tab" data-v="val">Werte</button>
    <button class="tab" data-v="set">Einstellungen</button>
  </nav>
</header>

<main>
<div class="banner" id="banner"></div>

<!-- ================= Übersicht ================= -->
<section class="view on" id="v-ov">
  <div class="grid kpis">
    <div class="panel kpi"><div class="l"><i style="background:var(--violet)"></i>Außen</div><div class="v" id="kAus">–</div><div class="s" id="kAusS"></div></div>
    <div class="panel kpi"><div class="l"><i style="background:var(--red)"></i>Vorlauf</div><div class="v" id="kVl">–</div><div class="s" id="kVlS"></div></div>
    <div class="panel kpi"><div class="l"><i style="background:var(--blue)"></i>Rücklauf</div><div class="v" id="kRl">–</div><div class="s" id="kRlS"></div></div>
    <div class="panel kpi"><div class="l"><i style="background:var(--teal)"></i>Warmwasser</div><div class="v" id="kWw">–</div><div class="s" id="kWwS"></div></div>
    <div class="panel kpi"><div class="l"><i style="background:var(--green)"></i>El. Leistung</div><div class="v" id="kEl">–</div><div class="s" id="kElS"></div></div>
    <div class="panel kpi"><div class="l"><i style="background:var(--amber2)"></i>Heizleistung</div><div class="v" id="kTh">–</div><div class="s" id="kThS"></div></div>
    <div class="panel kpi"><div class="l"><i style="background:var(--amber)"></i>Betrieb</div><div class="v" id="kBt" style="font-size:18px;padding-top:5px">–</div><div class="s" id="kBtS"></div></div>
    <div class="panel kpi" style="cursor:pointer" onclick="tabZeigen('en')"><div class="l"><i style="background:var(--teal2)"></i>AZ heute</div><div class="v" id="kAz">–</div><div class="s" id="kAzS"></div></div>
  </div>

  <div class="grid main2">
    <div class="panel schema">
      <div class="ph"><b>Anlage</b><span class="r" id="schemaTs"></span></div>
      <div class="pb">
        <svg viewBox="0 0 660 300" id="svg">
          <defs>
            <linearGradient id="tank" x1="0" y1="1" x2="0" y2="0">
              <stop offset="0" stop-color="#60a5fa" stop-opacity=".55"/><stop id="tankTop" offset="1" stop-color="#f26d6d" stop-opacity=".7"/>
            </linearGradient>
          </defs>
          <!-- Leitungen -->
          <path class="pipe" d="M178 120 H262"/><path class="pipe" d="M178 180 H262"/>
          <path class="pipe" d="M418 100 H448 V70 H478"/><path class="pipe" d="M418 130 H458 V110 H478"/>
          <path class="pipe" d="M418 175 H448 V205 H478"/><path class="pipe" d="M418 200 H438 V245 H478"/>
          <path id="fK1" class="fl" stroke="#2dd4bf" d="M178 120 H262"/>
          <path id="fK2" class="fl rev" stroke="#5eead4" d="M178 180 H262"/>
          <path id="fHv" class="fl" stroke="#f26d6d" d="M418 100 H448 V70 H478"/>
          <path id="fHr" class="fl rev" stroke="#60a5fa" d="M418 130 H458 V110 H478"/>
          <path id="fWv" class="fl" stroke="#f26d6d" d="M418 175 H448 V205 H478"/>
          <path id="fWr" class="fl rev" stroke="#60a5fa" d="M418 200 H438 V245 H478"/>
          <text class="bs" x="220" y="110" text-anchor="middle">KÄLTEKREIS</text>

          <!-- Außeneinheit -->
          <rect id="bAus" class="box" x="18" y="40" width="160" height="220"/>
          <text class="bt" x="30" y="60">AUSSENEINHEIT</text>
          <text class="bs" x="30" y="74" id="tAusName"></text>
          <g transform="translate(98,128)">
            <circle r="38" fill="none" stroke="#33414d" stroke-width="1.5"/>
            <g id="fan">
              <path d="M0 -6 C10 -20 6 -34 -2 -35 C-10 -26 -6 -14 0 -6Z" fill="#2dd4bf"/>
              <path d="M0 -6 C10 -20 6 -34 -2 -35 C-10 -26 -6 -14 0 -6Z" fill="#2dd4bf" transform="rotate(120)"/>
              <path d="M0 -6 C10 -20 6 -34 -2 -35 C-10 -26 -6 -14 0 -6Z" fill="#2dd4bf" transform="rotate(240)"/>
              <circle r="6" fill="#f5a524"/>
            </g>
          </g>
          <text class="bs" x="30" y="190">LUFT</text><text class="bv" x="166" y="190" text-anchor="end" id="tLuft">–</text>
          <text class="bs" x="30" y="208">VERDICHTER</text><text class="bv" x="166" y="208" text-anchor="end" id="tVd">–</text>
          <text class="bs" x="30" y="226">VENTILATOR</text><text class="bv" x="166" y="226" text-anchor="end" id="tVent">–</text>
          <text class="bs" x="30" y="244" id="tAusSt"></text>

          <!-- Inneneinheit -->
          <rect id="bInn" class="box" x="262" y="40" width="156" height="220"/>
          <text class="bt" x="274" y="60">INNENEINHEIT</text>
          <text class="bs" x="274" y="74" id="tInnName"></text>
          <text class="bs" x="274" y="100">VORLAUF</text><text class="bv" x="406" y="100" text-anchor="end" id="tTc3">–</text>
          <text class="bs" x="274" y="118">RÜCKLAUF</text><text class="bv" x="406" y="118" text-anchor="end" id="tTc0">–</text>
          <text class="bs" x="274" y="136">PUMPE</text><text class="bv" x="406" y="136" text-anchor="end" id="tPumpe">–</text>
          <text class="bs" x="274" y="154">DRUCK</text><text class="bv" x="406" y="154" text-anchor="end" id="tDruck">–</text>
          <g id="gHs" class="glow">
            <rect x="274" y="172" width="132" height="34" fill="none" stroke="#f5a524" stroke-dasharray="3 3"/>
            <path d="M282 189 q5 -9 10 0 t10 0 t10 0 t10 0" stroke="#f5a524" stroke-width="2" fill="none"/>
          </g>
          <text class="bs" x="330" y="186">HEIZSTAB</text><text class="bv" x="400" y="201" text-anchor="end" id="tHs">–</text>
          <text class="bs" x="274" y="228">EL. LEISTUNG</text><text class="bv" x="406" y="228" text-anchor="end" id="tEl">–</text>
          <text class="bs" x="274" y="246">HEIZLEISTUNG</text><text class="bv" x="406" y="246" text-anchor="end" id="tTh">–</text>

          <!-- Heizkreis -->
          <rect id="bHk" class="box" x="478" y="40" width="164" height="100"/>
          <text class="bt" x="490" y="60">HEIZKREIS</text>
          <g transform="translate(600,50)" stroke="#5d6b77" stroke-width="1.6" fill="none">
            <path d="M0 0 v22 M7 0 v22 M14 0 v22 M21 0 v22 M28 0 v22 M-3 4 h34 M-3 18 h34"/>
          </g>
          <text class="bs" x="490" y="86">RAUM</text><text class="bv" x="630" y="86" text-anchor="end" id="tRaum">–</text>
          <text class="bs" x="490" y="104">VL SOLL</text><text class="bv" x="630" y="104" text-anchor="end" id="tVlSoll">–</text>
          <text class="bs" x="490" y="124" id="tHkSt"></text>

          <!-- Warmwasser -->
          <rect id="bWw" class="box" x="478" y="160" width="164" height="100"/>
          <text class="bt" x="490" y="180">WARMWASSER</text>
          <rect x="604" y="172" width="26" height="76" rx="9" fill="none" stroke="#5d6b77" stroke-width="1.5"/>
          <rect id="tankFill" x="607" y="175" width="20" height="70" rx="7" fill="url(#tank)"/>
          <text class="bs" x="490" y="206">IST</text><text class="bv" x="592" y="206" text-anchor="end" id="tWw">–</text>
          <text class="bs" x="490" y="224">SOLL</text><text class="bv" x="592" y="224" text-anchor="end" id="tWwSoll">–</text>
          <text class="bs" x="490" y="244" id="tWwSt"></text>

          <text id="tBetrieb" x="340" y="26" text-anchor="middle" font-family="ui-monospace,Consolas,monospace" font-size="13" fill="#f5a524" letter-spacing="2"></text>
          <text id="tAussenT" x="98" y="26" text-anchor="middle" font-family="ui-monospace,Consolas,monospace" font-size="11" fill="#a78bfa"></text>
        </svg>
      </div>
    </div>
    <div class="panel">
      <div class="ph"><b>Kältekreis</b><span class="r" id="kkBadge"></span></div>
      <div class="pb"><dl class="kv" id="kkKv"></dl><div class="empty" id="kkNone" style="display:none">Keine Kältekreis-Werte vorhanden.</div></div>
    </div>
  </div>

  <div class="panel" style="margin-top:14px">
    <div class="ph"><b>Verlauf</b>
      <div class="rng" id="rng"><button data-h="1">1 h</button><button data-h="6">6 h</button><button data-h="12">12 h</button><button data-h="24" class="on">24 h</button><button data-h="48">48 h</button></div>
    </div>
    <div class="legend" id="legend"></div>
    <div class="chartwrap" id="cw"><canvas id="chart"></canvas><div class="tip" id="tip"></div></div>
  </div>

  <div class="grid cols3" id="panels"></div>
</section>

<!-- ================= Energie ================= -->
<section class="view" id="v-en">
  <div class="grid kpis" id="enKpis"></div>
  <div class="panel" style="margin-top:14px">
    <div class="ph"><b>Wärme &amp; Strom</b>
      <div class="rng" id="enRng"><button data-m="std">Stunden</button><button data-m="tag" class="on">Tage</button><button data-m="mon">Monate</button></div>
    </div>
    <div class="legend"><span><i style="background:var(--amber)"></i>Wärme erzeugt</span><span><i style="background:var(--teal)"></i>Strom verbraucht</span><span><i style="background:var(--green)"></i>Arbeitszahl</span></div>
    <div class="chartwrap" id="ecw"><canvas id="echart"></canvas><div class="tip" id="etip"></div></div>
    <div class="pb" style="padding-top:0"><div class="note" id="enQuelle"></div>
      <div class="acts" style="margin-top:8px"><button class="btn" id="btnAufz">Aufzeichnungen jetzt abrufen</button><span class="msg" id="msgAufz"></span></div></div>
  </div>
  <div class="grid cols3">
    <div class="panel"><div class="ph"><b>Tabelle</b><span class="r" id="enTabT"></span></div><div class="pb" style="overflow-x:auto"><table class="tbl" id="enTab"></table></div></div>
    <div class="panel"><div class="ph"><b>Zählerstände</b><span class="r">seit Inbetriebnahme</span></div><div class="pb"><dl class="kv" id="enZaehler"></dl></div></div>
  </div>
</section>

<!-- ================= Werte ================= -->
<section class="view" id="v-val">
  <div class="panel">
    <div class="ph"><b>Alle Werte &amp; MQTT-Topics</b><span class="r" id="valAnz"></span></div>
    <div class="pb" style="padding-bottom:0">
      <div class="werkzeug">
        <input class="search" id="flt" placeholder="Filter …">
        <select class="search" id="fltMq"><option value="">alle Werte</option><option value="an">nur gesendete</option><option value="aus">nur nicht gesendete</option></select>
        <button class="btn" id="btnAlleAn">Angezeigte senden</button>
        <button class="btn" id="btnAlleAus">Angezeigte nicht senden</button>
        <span class="msg" id="msgAusw"></span>
      </div>
      <div class="note" id="auswNote">Haken = Wert wird per MQTT gesendet. Änderungen gelten sofort. Abgewählte Werte werden beim Broker gelöscht (bei Retain), damit dort kein alter Wert stehen bleibt.</div>
    </div>
    <div class="pb" style="overflow-x:auto"><table class="tbl" id="allTbl"></table></div>
  </div>
</section>

<!-- ================= Einstellungen ================= -->
<section class="view" id="v-set">
  <div class="grid" style="gap:14px">
    <div class="panel"><div class="ph"><b>Gateway · Connect-Key K 40 RF</b><span class="r" id="tokStatus"></span></div><div class="pb">
      <div class="form">
        <div class="f"><label>IP-Adresse / Hostname</label><input type="text" id="c_gw_host" placeholder="z. B. 192.168.200.40"><div class="h">Connect-Key im Heimnetz (Liste des Routers)</div></div>
        <div class="f span2"><label>&nbsp;</label><div class="acts" style="margin-top:0"><button class="btn" id="btnSuchen">Im Netzwerk suchen</button><button class="btn" id="btnTestGw">Verbindung testen</button></div></div>
      </div>
      <div class="found" id="gefunden"></div>
      <div class="acts" style="margin-top:8px"><span class="msg" id="msgGw"></span></div>

      <div class="sub2">
        <h3>Zugang einrichten (einmalig)</h3>
        <ol class="steps">
          <li><b>Login</b> und <b>Pass</b> vom Aufkleber des Connect-Key bzw. vom beiliegenden Infoblatt eintragen (Bindestriche dürfen bleiben).</li>
          <li>Am Connect-Key die Tasten <span class="key">WLAN</span> und <span class="key">Wireless</span> <b>gleichzeitig 1 Sekunde</b> drücken – die LEDs blinken kurz blau.</li>
          <li>Innerhalb von <b>5 Minuten</b> auf „Token anfordern“ klicken. Login und Pass werden nicht gespeichert.</li>
        </ol>
        <div class="form">
          <div class="f"><label>Login</label><input type="text" id="t_login" autocomplete="off"></div>
          <div class="f"><label>Pass</label><input type="password" id="t_pass" autocomplete="new-password"></div>
          <div class="f"><label>Client-Name</label><input type="text" id="c_gw_client_name"><div class="h">Name, unter dem das Token im Gateway steht</div></div>
        </div>
        <div class="acts"><button class="btn pri" id="btnToken">Token anfordern</button><span class="msg" id="msgTok"></span></div>
        <div class="note">Das Gateway kann nur eine begrenzte Zahl Tokens speichern. Ein Token läuft nicht ab – bitte nur bei Bedarf ein neues anfordern.</div>
      </div>

      <div class="sub2">
        <h3>Tokens auf dem Gateway</h3>
        <div class="acts" style="margin-top:0"><button class="btn" id="btnTokListe">Tokens anzeigen</button><span class="msg" id="msgTokListe"></span></div>
        <div style="overflow-x:auto;margin-top:10px"><table class="tbl" id="tokTbl"></table></div>
        <div class="form" style="margin-top:14px">
          <div class="f"><label>Vorhandenes Token eintragen</label><input type="password" id="t_manuell" autocomplete="new-password" placeholder="nur falls schon eines vorhanden ist"></div>
          <div class="f"><label>&nbsp;</label><button class="btn" id="btnTokManuell">Übernehmen</button></div>
        </div>
      </div>
    </div></div>

    <div class="panel"><div class="ph"><b>Abfrage</b><span class="r" id="abfInfo"></span></div><div class="pb">
      <div class="form">
        <div class="f"><label>Intervall (s)</label><input type="number" id="c_gw_intervall_s" min="5" step="1"><div class="h">Messwerte, Standard 30 s</div></div>
        <div class="f"><label>Langsame Werte (s)</label><input type="number" id="c_gw_langsam_s" min="10" step="1"><div class="h">Zähler, Status, Signale · Standard 120 s</div></div>
        <div class="f"><label>Timeout (s)</label><input type="number" id="c_gw_timeout_s" min="2" step="1"></div>
        <div class="f"><label class="chk"><input type="checkbox" id="c_gw_signale"> Signale lesen (/signals)</label><div class="h">zusätzliche Rohwerte der Anlage</div></div>
        <div class="f"><label class="chk"><input type="checkbox" id="c_gw_aufzeichnungen"> Energie-Aufzeichnungen lesen</label><div class="h">Tages-/Monatswerte, stündlich</div></div>
      </div>
      <div class="acts"><button class="btn" id="btnErkennen">Werte neu erkennen</button><span class="msg" id="msgErk"></span></div>
    </div></div>

    <div class="panel"><div class="ph"><b>MQTT</b></div><div class="pb">
      <div class="form">
        <div class="f"><label class="chk"><input type="checkbox" id="c_mq_aktiv"> MQTT aktiv</label></div>
        <div class="f"><label>Broker</label><input type="text" id="c_mq_host" placeholder="z. B. 192.168.200.10"></div>
        <div class="f"><label>Port</label><input type="number" id="c_mq_port"></div>
        <div class="f"><label>Benutzer</label><input type="text" id="c_mq_benutzer" autocomplete="off"></div>
        <div class="f"><label>Passwort</label><input type="password" id="c_mq_passwort" autocomplete="new-password"><div class="h">leer lassen = unverändert</div></div>
        <div class="f"><label>Client-ID</label><input type="text" id="c_mq_client_id"></div>
        <div class="f"><label>Basis-Topic</label><input type="text" id="c_mq_basis_topic"><div class="h">z. B. bosch_wp → bosch_wp/temperatur/aussen · leer = ohne</div></div>
        <div class="f"><label>Senden erzwingen nach (s)</label><input type="number" id="c_mq_erzwingen_s" min="0"><div class="h">nur bei „nur Änderungen“</div></div>
        <div class="f"><label class="chk"><input type="checkbox" id="c_mq_retain"> Retain setzen</label></div>
        <div class="f"><label class="chk"><input type="checkbox" id="c_mq_nur_aenderungen"> Nur Änderungen senden</label></div>
        <div class="f"><label class="chk"><input type="checkbox" id="c_mq_texte"> Zustände zusätzlich als Text (…_text)</label></div>
        <div class="f"><label class="chk"><input type="checkbox" id="c_mq_signale"> Signale senden (signale/…)</label></div>
        <div class="f"><label class="chk"><input type="checkbox" id="c_mq_json_topic"> Zusätzlich alles als JSON (…/json)</label></div>
      </div>
      <div class="note" id="mqAuswNote"></div>
      <div class="acts"><button class="btn" id="btnTestMq">Broker testen</button><span class="msg" id="msgMq"></span></div>
    </div></div>

    <div class="panel"><div class="ph"><b>Webseite</b></div><div class="pb">
      <div class="form">
        <div class="f"><label>Port</label><input type="number" id="c_web_port"><div class="h">Seite ist im ganzen Netzwerk erreichbar</div></div>
        <div class="f"><label>Titel</label><input type="text" id="c_web_titel"></div>
      </div>
    </div></div>

    <div class="acts" style="margin-top:0"><button class="btn pri" id="btnSave">Speichern</button><span class="msg" id="msgSave"></span></div>

    <div class="panel"><div class="ph"><b>Protokoll</b><span class="r" id="cfgPath"></span></div><div class="pb"><div class="log" id="log"></div></div></div>
  </div>
</section>
</main>

<script>
const $=id=>document.getElementById(id);
const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const nf=(v,d=0)=>v==null||isNaN(v)?'–':Number(v).toLocaleString('de-DE',{minimumFractionDigits:d,maximumFractionDigits:d});
function pw(w,html=true){ if(w==null) return '–'; const a=Math.abs(w);
  if(a>=1000){const s=nf(w/1000,2);return html?s+'<small>kW</small>':s+' kW'}
  return html?nf(w)+'<small>W</small>':nf(w)+' W'}
function pws(w){ if(w==null) return '–'; return Math.abs(w)>=1000? nf(w/1000,2)+' kW' : nf(w)+' W'}
function tc(v,d=1,html=true){ return v==null?'–':nf(v,d)+(html?'<small>°C</small>':' °C'); }
let META=[], MV=0, MI={}, D=null, hours=24, HIST=null, EN=null, enMode='tag';
let MQAUS=new Set(), SIG_AN=true, AV=-1, WKEY='', WZELLEN={};
// Lüfter-Animation: dreht exakt um die Nabe, läuft sanft an und aus
let fanZiel=0, fanTempo=0, fanWinkel=0, fanZeit=0;
function fanSchritt(t){
  const dt=fanZeit?Math.min(.1,(t-fanZeit)/1000):0; fanZeit=t;
  fanTempo+=(fanZiel-fanTempo)*Math.min(1,dt*1.2);
  if(fanZiel===0&&fanTempo<2) fanTempo=0;
  if(fanTempo>0){ fanWinkel=(fanWinkel+fanTempo*dt)%360; const f=document.getElementById('fan'); if(f) f.setAttribute('transform','rotate('+fanWinkel.toFixed(2)+')'); }
  requestAnimationFrame(fanSchritt);
}
requestAnimationFrame(fanSchritt);

// ---------- Tabs ----------
function tabZeigen(v){ const t=document.querySelector('.tab[data-v="'+v+'"]'); if(t) t.click(); }
document.querySelectorAll('.tab').forEach(b=>b.onclick=()=>{
  document.querySelectorAll('.tab').forEach(x=>x.classList.toggle('on',x===b));
  document.querySelectorAll('.view').forEach(v=>v.classList.toggle('on',v.id==='v-'+b.dataset.v));
  if(b.dataset.v==='set') loadCfg();
  if(b.dataset.v==='ov') drawChart();
  if(b.dataset.v==='en') loadEnergie();
  if(b.dataset.v==='val') renderAll();
  history.replaceState(null,'','#'+b.dataset.v);
});
if(location.hash){ tabZeigen(location.hash.slice(1)); }

// ---------- Daten ----------
function W(id){ return D&&D.werte[id]; }
function K(k){ return D&&D.kern[k]; }
function kv_(k){ const x=K(k); return x&&typeof x.v==='number'?x.v:null; }
function kt(k){ const x=K(k); return x?(x.t!=null?x.t:x.v):null; }
function calc(id){ const w=W('calc:'+id); return w?w.v:null; }
function wtext(id){ const w=W(id), m=MI[id]; if(!w) return '–';
  if(w.t!=null) return w.t; if(w.v==null) return '–';
  if(typeof w.v==='number') return nf(w.v,m?m.d:1)+(m&&m.u?' '+m.u:'');
  return String(w.v)+(m&&m.u?' '+m.u:''); }

async function poll(){
  try{
    const r=await fetch('api/data',{cache:'no-store'}); D=await r.json();
    if(D.meta_version!==MV||D.auswahl_version!==AV) await loadMeta();
    render();
  }catch(e){ $('dGw').className='dot err'; showBanner('Keine Verbindung zum Dashboard-Programm.'); }
  setTimeout(poll,3000);
}
async function loadMeta(){ try{ const r=await fetch('api/meta',{cache:'no-store'}); const j=await r.json(); META=j.werte; MV=j.meta_version; MI={}; for(const m of META) MI[m.id]=m;
  MQAUS=new Set(j.mqtt_aus||[]); SIG_AN=j.mqtt_signale!==false; AV=j.auswahl_version; }catch(e){} }
function showBanner(t,info){const b=$('banner'); b.innerHTML=t; b.className='banner'+(info?' info':''); b.style.display=t?'block':'none';}
function kv(el,rows){ el.innerHTML=rows.map(r=>r[0]==='§'?`<dt class="sec">${esc(r[1])}</dt>`:`<dt>${esc(r[0])}</dt><dd title="${esc(String(r[1]).replace(/<[^>]+>/g,''))}">${r[1]}</dd>`).join(''); }
function badge(t,cls){ return `<span class="badge ${cls||''}">${esc(t)}</span>`; }

function render(){
  const st=D.status, mq=D.mqtt;
  const gwCls=st.verbunden?'ok':(!D.gateway.host||!D.gateway.token)?'warn':'err';
  $('dGw').className='dot '+gwCls;
  $('dMq').className='dot '+(mq.aktiv?(mq.verbunden?'ok':'err'):'off');
  // Hinweisleiste
  if(!D.gateway.host||!D.gateway.token) showBanner('Noch kein Zugang zum Gateway eingerichtet – <a onclick="tabZeigen(\'set\')">Einstellungen öffnen</a> und ein Token anfordern.',true);
  else if(st.token_ungueltig) showBanner('Das Gateway lehnt das Token ab. <a onclick="tabZeigen(\'set\')">Neues Token anfordern</a>.');
  else if(st.erkennung){ const p=st.erkennung; const pc=Math.min(100,Math.round(100*p.fertig/Math.max(1,p.gesamt)));
    showBanner(`Erkennung läuft (${esc(p.schritt)}) – ${p.fertig} von ca. ${p.gesamt} Abfragen<div class="prog"><i style="width:${pc}%"></i></div>`,true); }
  else if(!st.verbunden) showBanner('Gateway: '+esc(st.fehler||st.zustand||'nicht verbunden'));
  else showBanner('');
  // Kopfzeile
  const mods=modulListe(), inn=mods.find(m=>/XCU_THH|CS\d/i.test(m.ident+' '+m.name)), aus=mods.find(m=>/XCU_SRH|OR-/i.test(m.ident+' '+m.name));
  const name=[inn&&inn.name, aus&&aus.name].filter(Boolean).join(' · ')||'Bosch Wärmepumpe';
  $('sub').textContent=name+(st.letzte_abfrage?' · '+new Date(st.letzte_abfrage*1000).toLocaleTimeString('de-DE'):'');
  if(D.titel && $('title').textContent!==D.titel){$('title').textContent=D.titel; document.title=D.titel;}
  renderKpis(); renderSchema(inn,aus); renderPanels(mods);
  if($('v-val').classList.contains('on')) renderAll();
  if($('v-set').classList.contains('on')) renderSetInfo();
}
function modulListe(){ if(!D) return []; for(const k in D.extra){ if(k.indexOf('/system/basicInfo')===0) return D.extra[k]||[]; } return []; }

function renderKpis(){
  const aus=kv_('aussen'); $('kAus').innerHTML=tc(aus); $('kAusS').textContent=kv_('tl2')!=null?'Luft WP '+nf(kv_('tl2'),1)+' °C':'';
  $('kVl').innerHTML=tc(kv_('vorlauf')); $('kVlS').textContent=kv_('vorlauf_soll')!=null?'Soll '+nf(kv_('vorlauf_soll'),1)+' °C':'';
  $('kRl').innerHTML=tc(kv_('ruecklauf')); $('kRlS').textContent=calc('spreizung')!=null?'Spreizung '+nf(calc('spreizung'),1)+' K':'';
  $('kWw').innerHTML=tc(kv_('ww')); const ws=[]; if(kv_('ww_soll')!=null) ws.push('Soll '+nf(kv_('ww_soll'),0)+' °C'); if(kt('ww_stufe')) ws.push(kt('ww_stufe')); $('kWwS').textContent=ws.join(' · ');
  const el=calc('el_leistung'); $('kEl').innerHTML=pw(el);
  const hz=kv_('heizstab_w')!=null?kv_('heizstab_w'):(kv_('heizstab_kw')!=null?kv_('heizstab_kw')*1000:null);
  $('kElS').textContent=(kv_('verdichter_w')!=null?'Verd. '+pws(kv_('verdichter_w')):'')+(hz?' · Heizstab '+pws(hz):'');
  const th=calc('th_leistung'); $('kTh').innerHTML=th==null?'–':pw(th); $('kThS').textContent=calc('cop_aktuell')!=null?'AZ momentan ≈ '+nf(calc('cop_aktuell'),1):(th==null?'nicht ermittelbar':'geschätzt');
  const bt=calc('betrieb')||'–'; $('kBt').textContent=bt;
  const bs=[]; if(kv_('modulation')!=null) bs.push('Modulation '+nf(kv_('modulation'))+' %'); if(kv_('drehzahl')!=null) bs.push('Verd. '+nf(kv_('drehzahl'))+' %'); $('kBtS').textContent=bs.join(' · ');
  const s=D.energie&&D.energie.summen||{}; const h=s.heute||{}, j=s.jahr||{};
  $('kAz').innerHTML=h.cop!=null?nf(h.cop,2):'–';
  $('kAzS').textContent=(h.waerme!=null?nf(h.waerme,1)+' kWh Wärme':'')+(j.cop!=null?' · JAZ '+nf(j.cop,2):'');
}

function setFlow(id,on,rev){const e=$(id); if(!e) return; e.classList.toggle('on',!!on); if(rev!==undefined) e.classList.toggle('rev',!!rev);}
function txt(id,t){ $(id).textContent=t; }
function renderSchema(inn,aus){
  const st=K('status'), sv=st?st.v:null, anf=String((K('anforderung')||{}).v||'');
  const vd=kv_('verdichter_w'), dz=kv_('drehzahl'), fan=kv_('ventilator');
  const laeuft=(dz!=null&&dz>0)||(vd!=null&&vd>30)||sv==='heating'||sv==='cooling'||sv==='defrost';
  const abt=sv==='defrost'||sv==='passive_defrost';
  const bt=calc('betrieb')||'';
  txt('tBetrieb',bt.toUpperCase()); $('tBetrieb').setAttribute('fill',abt?'#60a5fa':(sv==='alarm'?'#f26d6d':'#f5a524'));
  txt('tAussenT',kv_('aussen')!=null?'AUSSEN '+nf(kv_('aussen'),1)+' °C':'');
  txt('tAusName',aus?aus.name:''); txt('tInnName',inn?inn.name:'');
  // Drehzahl der Animation folgt dem Ventilator (0–100 %), sonst fester Wert, wenn die WP läuft
  fanZiel=abt?0:(fan!=null?(fan>0?140+fan*3.4:0):(laeuft?300:0));
  txt('tLuft',kv_('tl2')!=null?nf(kv_('tl2'),1)+' °C':(kv_('aussen')!=null?nf(kv_('aussen'),1)+' °C':'–'));
  txt('tVd',dz!=null?nf(dz)+' %':(vd!=null?pws(vd):'–'));
  txt('tVent',fan!=null?nf(fan)+' %':'–');
  txt('tAusSt',st?String(st.t||st.v).toUpperCase():'');
  $('bAus').classList.toggle('act',laeuft);
  setFlow('fK1',laeuft&&!abt,abt); setFlow('fK2',laeuft&&!abt,!abt);
  if(abt){ setFlow('fK1',true,true); setFlow('fK2',true,false); }
  txt('tTc3',kv_('tc3')!=null?nf(kv_('tc3'),1)+' °C':(kv_('vorlauf')!=null?nf(kv_('vorlauf'),1)+' °C':'–'));
  txt('tTc0',kv_('tc0')!=null?nf(kv_('tc0'),1)+' °C':(kv_('ruecklauf')!=null?nf(kv_('ruecklauf'),1)+' °C':'–'));
  const fl=kv_('volumenstrom'), pu=kv_('pumpe');
  txt('tPumpe',fl!=null?nf(fl)+' '+((K('volumenstrom')||{}).u||''):(pu!=null?nf(pu)+' %':'–'));
  txt('tDruck',kv_('druck')!=null?nf(kv_('druck'),2)+' bar':'–');
  const hz=kv_('heizstab_w')!=null?kv_('heizstab_w'):(kv_('heizstab_kw')!=null?kv_('heizstab_kw')*1000:null);
  const hzs=String((K('heizstab_status')||{}).v||'');
  txt('tHs',hz!=null?pws(hz):((K('heizstab_status')||{}).t||'–'));
  $('gHs').classList.toggle('on',(hz!=null&&hz>0)||(hzs&&hzs!=='off'&&hzs!=='alarm'));
  txt('tEl',pws(calc('el_leistung'))); txt('tTh',calc('th_leistung')!=null?pws(calc('th_leistung')):'–');
  $('bInn').classList.toggle('act',laeuft||(hz!=null&&hz>0));
  // Heizkreis / Warmwasser
  const ventil=(K('ww_ventil')||{}).v;
  const anfs=anf.split(','), dhw=anfs.some(a=>a.indexOf('dhw')===0), ch=anfs.some(a=>a==='ch'||a==='ch_heat');
  const wwAktiv=(ventil===1||ventil==='on'||ventil==='1')||(dhw&&!ch&&(laeuft||(hz||0)>0));
  const hkAktiv=!wwAktiv&&(ch||String((K('hk_pumpe')||{}).v)==='on')&&(laeuft||(hz||0)>0||String((K('hk_pumpe')||{}).v)==='on');
  setFlow('fHv',hkAktiv); setFlow('fHr',hkAktiv); setFlow('fWv',wwAktiv); setFlow('fWr',wwAktiv);
  $('bHk').classList.toggle('act',hkAktiv); $('bWw').classList.toggle('act',wwAktiv);
  txt('tRaum',kv_('hk_raum')!=null?nf(kv_('hk_raum'),1)+' °C':(kv_('hk_raum_soll')!=null?'Soll '+nf(kv_('hk_raum_soll'),1)+' °C':'–'));
  txt('tVlSoll',kv_('vorlauf_soll')!=null?nf(kv_('vorlauf_soll'),1)+' °C':'–');
  txt('tHkSt',String(kt('hk_status')||kt('hk_suwi')||'').toUpperCase());
  const ww=kv_('ww'); txt('tWw',ww!=null?nf(ww,1)+' °C':'–'); txt('tWwSoll',kv_('ww_soll')!=null?nf(kv_('ww_soll'),0)+' °C':'–');
  txt('tWwSt',String(kt('ww_status')||kt('ww_stufe')||'').toUpperCase());
  const lvl=ww==null?0:Math.max(.08,Math.min(1,(ww-15)/45));
  $('tankFill').setAttribute('y',175+70*(1-lvl)); $('tankFill').setAttribute('height',70*lvl);
  const ms=D.status.dauer_ms; $('schemaTs').textContent=ms?'Abfrage '+(ms<1000?ms+' ms':nf(ms/1000,1)+' s'):'';
}

function famWerte(fam,idx,ohne){ return META.filter(m=>m.familie===fam&&(idx==null||m.index===idx)&&!(ohne&&ohne(m))); }
function kurz(label){ const i=label.indexOf(' · '); return i>=0?label.slice(i+3):label; }
function renderPanels(mods){
  // Kältekreis: Werte der Wärmeerzeuger (ohne Energie/Zähler)
  const hs=famWerte('hs',null,m=>m.gruppe==='energie'||/#/.test(m.id)&&/numberOfStarts|workingTime/.test(m.id));
  const extra=['/heatSources/sensors/evaporatorTemp_tl2','/heatSources/sensors/evaporatorTemp_tl1','/signals/SRC.CUHP.HP1.DripPanTemp','/heatSources/numberOfRefrigerantCircuitsOnline'];
  const idxs=[...new Set(hs.map(m=>m.index))];
  const rows=[];
  for(const i of idxs){ if(idxs.length>1) rows.push(['§','Wärmeerzeuger '+i.replace(/\D/g,'')]);
    for(const m of hs.filter(x=>x.index===i)) if(W(m.id)) rows.push([kurz(m.label),wtext(m.id)]); }
  for(const id of extra) if(MI[id]&&W(id)) rows.push([MI[id].label.replace(/^Signal · /,'').replace(/ \(.*\)$/,''),wtext(id)]);
  kv($('kkKv'),rows); $('kkNone').style.display=rows.length?'none':'block';
  const st=K('status'); $('kkBadge').innerHTML=st?badge(st.t||st.v,st.v==='alarm'?'err':(st.v==='defrost'||st.v==='passive_defrost')?'info':st.v==='idle'?'':'ok'):'';

  const P=[];
  // Heizkreise
  for(const i of [...new Set(META.filter(m=>m.familie==='hc').map(m=>m.index))]){
    const r=famWerte('hc',i).filter(m=>W(m.id)).map(m=>[kurz(m.label),wtext(m.id)]);
    const s=W('/heatingCircuits/'+i+'/overallStatus');
    P.push(panel('Heizkreis '+i.replace(/\D/g,''),r,s?badge(s.t||s.v,String(s.v).indexOf('enabled')>0||String(s.v).indexOf('_on')>0?'ok':''):''));
  }
  // Warmwasser
  const ww=[]; for(const id of ['/heatSources/dhw/cylinderTemperature','/heatSources/dhw/cylinderUpperTemp','/heatSources/smartFunction/active']) if(MI[id]&&W(id)) ww.push([MI[id].label,wtext(id)]);
  for(const i of [...new Set(META.filter(m=>m.familie==='dhw').map(m=>m.index))]){
    if(ww.length) ww.push(['§','Warmwasserkreis '+i.replace(/\D/g,'')]);
    for(const m of famWerte('dhw',i)) if(W(m.id)) ww.push([kurz(m.label),wtext(m.id)]); }
  if(ww.length) P.push(panel('Warmwasser',ww,''));
  // System
  const sy=[]; const g=id=>{ if(MI[id]&&W(id)) sy.push([MI[id].label,wtext(id)]); };
  ['/heatSources/actualHeatDemand','/heatSources/systemPressure','/heatSources/numberOfStarts','/heatSources/workingTime/totalSystem','/heatSources/fallbackOperation/status','/heatSources/pvContactState','/heatSources/emStatus','/system/powerGuard/active','/system/powerLimitation/active'].forEach(g);
  for(const m of META) if(/^\/heatSources\/externalInputs\/input\d/.test(m.id)&&W(m.id)) sy.push([m.label,wtext(m.id)]);
  const begr=META.filter(m=>m.gruppe==='system'&&/powerConstraints\/(?!affectedDomain)/.test(m.id)&&W(m.id));
  const aktiv=begr.filter(m=>W(m.id).v==='active');
  if(begr.length){ sy.push(['§','Einschränkungen']); if(!aktiv.length) sy.push(['Begrenzungen','<span class="badge ok">keine aktiv</span>']);
    for(const m of aktiv) sy.push([m.label.replace('Begrenzung: ',''),'<span class="badge warn">aktiv</span>']);
    for(const m of META) if(/affectedDomain/.test(m.id)&&W(m.id)&&W(m.id).v) sy.push([m.label,wtext(m.id)]); }
  const tarif=META.filter(m=>m.gruppe==='tarif'&&W(m.id));
  if(tarif.length){ sy.push(['§','Variabler Stromtarif']); for(const m of tarif) sy.push([m.label.replace(/^Tarif:? ?/,''),wtext(m.id)]); }
  if(sy.length) P.push(panel('System',sy,''));
  // Räume / Funk / Solar / Lüftung / Pool
  for(const [fam,titel] of [['zone','Zone'],['dev','Funkgerät'],['sc','Solar'],['vent','Lüftung']]){
    for(const i of [...new Set(META.filter(m=>m.familie===fam).map(m=>m.index))]){
      const r=famWerte(fam,i).filter(m=>W(m.id)).map(m=>[kurz(m.label),wtext(m.id)]);
      const nm=W('/zones/'+i+'/name')||W('/devices/'+i+'/name');
      if(r.length) P.push(panel(titel+(fam==='sc'||fam==='vent'?'':' '+i.replace(/\D/g,''))+(nm&&nm.v?' · '+nm.v:''),r,''));
    }
  }
  if(MI['/pool/currentTemp']&&W('/pool/currentTemp')) P.push(panel('Pool',[['Temperatur',wtext('/pool/currentTemp')]],''));
  // Meldungen
  const ml=D.extra['/notifications#codes']||[];
  let mh=ml.length?'<table class="tbl"><tr><th>Anzeigecode</th><th>Ursache</th><th>Quelle</th></tr>'+ml.map(m=>`<tr><td>${esc(m.dcd)}</td><td>${esc(m.ccd)}</td><td>${esc(m.orig)}</td></tr>`).join('')+'</table><div class="note">Bedeutung der Codes: Bedienungs- bzw. Installationsanleitung der Wärmepumpe.</div>':'<div class="empty">Keine aktiven Meldungen.</div>';
  if(!MI['/notifications#anzahl']) mh='<div class="empty">Meldungen werden vom Gateway nicht geliefert.</div>';
  P.push(`<div class="panel"><div class="ph"><b>Meldungen</b><span class="r">${ml.length?badge(ml.length+' aktiv','err'):badge('keine','ok')}</span></div><div class="pb">${mh}</div></div>`);
  // Anlage
  const an=[]; for(const m of mods) an.push([m.ident,esc((m.name?m.name+' · ':'')+'SW '+m.version)]);
  for(const k of ['/gateway/brand','/gateway/versionFirmware','/gateway/versionHardware','/gateway/eth/ip/ipv4','/gateway/wifi/ip/ipv4','/gateway/wifi/ssid','/system/type','/system/bus']) if(MI[k]&&W(k)) an.push([MI[k].label,esc(wtext(k))]);
  if(an.length) P.push(panel('Anlage &amp; Gateway',an,'',true).replace('<dl class="kv">','<dl class="kv wrap">'));
  const html=P.join('');
  if(html!==$('panels').dataset.h){ $('panels').innerHTML=html; $('panels').dataset.h=html; }
}
function panel(titel,rows,rechts,roh){
  const body=rows.map(r=>r[0]==='§'?`<dt class="sec">${esc(r[1])}</dt>`:`<dt>${esc(r[0])}</dt><dd>${(roh||String(r[1]).indexOf('<span')===0)?r[1]:esc(r[1])}</dd>`).join('');
  return `<div class="panel"><div class="ph"><b>${titel}</b><span class="r">${rechts||''}</span></div><div class="pb"><dl class="kv">${body}</dl></div></div>`;
}

// ---------- Werte-Tabelle ----------
function gesperrt(m){ return m.familie==='signal'&&!SIG_AN; }
function sendet(m){ return !MQAUS.has(m.id)&&!gesperrt(m); }
function gefiltert(){
  const f=$('flt').value.toLowerCase(), mq=$('fltMq').value;
  return META.filter(m=>{
    if(mq==='an'&&!sendet(m)) return false;
    if(mq==='aus'&&sendet(m)) return false;
    if(!f) return true;
    return (m.gruppe+' '+(GRP[m.gruppe]||'')+' '+m.label+' '+m.topic+' '+wtext(m.id)+' '+m.pfad).toLowerCase().includes(f);
  });
}
function renderAll(neu){
  if(!D||!META.length) return;
  const key=[MV,AV,$('flt').value,$('fltMq').value,D.basis_topic].join('|');
  if(!neu&&key===WKEY){ for(const id in WZELLEN) WZELLEN[id].textContent=wtext(id); return; }   // nur Werte auffrischen
  WKEY=key;
  const base=D.basis_topic?D.basis_topic+'/':'', L=gefiltert();
  const grp={}; for(const m of L){ const g=grp[m.gruppe]||(grp[m.gruppe]={n:0,an:0,frei:0}); g.n++; if(!gesperrt(m)){g.frei++; if(sendet(m)) g.an++;} }
  let h='<tr><th class="mq" title="per MQTT senden">MQTT</th><th class="l">Bezeichnung</th><th>Wert</th><th style="text-align:left">MQTT-Topic</th><th style="text-align:left">Quelle (API)</th></tr>';
  let last='';
  for(const m of L){
    if(m.gruppe!==last){ const g=grp[m.gruppe]; last=m.gruppe;
      h+=`<tr class="grp"><td class="mq"><input type="checkbox" class="grpchk" data-g="${esc(m.gruppe)}" ${g.frei?'':'disabled'} ${g.frei&&g.an===g.frei?'checked':''} data-halb="${g.an>0&&g.an<g.frei?1:0}" title="ganze Gruppe"></td><td colspan="4">${esc(GRP[m.gruppe]||m.gruppe)}<span class="cnt">${g.an} von ${g.n} gesendet</span></td></tr>`; }
    const sp=gesperrt(m), an=sendet(m);
    h+=`<tr class="${an?'':'aus'}"><td class="mq"><input type="checkbox" data-id="${esc(m.id)}" ${an?'checked':''} ${sp?'disabled title="Signale sind unter Einstellungen → MQTT abgeschaltet"':''}></td>`+
       `<td class="t" style="color:var(--txt)">${esc(m.label)}</td><td class="wv" data-w="${esc(m.id)}">${esc(wtext(m.id))}</td>`+
       `<td style="text-align:left" class="topic">${esc(base+m.topic)}</td><td style="text-align:left" class="pfad">${esc(m.pfad||'berechnet')}</td></tr>`;
  }
  const tb=$('allTbl'); tb.innerHTML=h;
  tb.querySelectorAll('input[data-halb="1"]').forEach(c=>c.indeterminate=true);
  WZELLEN={}; tb.querySelectorAll('td.wv').forEach(td=>WZELLEN[td.dataset.w]=td);
  const alle=META.length, an=META.filter(sendet).length;
  $('valAnz').textContent=(L.length!==alle?L.length+' von '+alle+' Werten':alle+' Werte')+' · '+an+' per MQTT';
}
async function auswahlSetzen(ids,senden){
  if(!ids.length){ msg('msgAusw','keine passenden Werte','err'); return; }
  msg('msgAusw','speichere …');
  try{ const j=await post('api/mqtt_auswahl',{ids:ids,senden:senden});
    if(!j.ok){ msg('msgAusw',j.fehler||'Fehler','err'); renderAll(true); return; }
    ids.forEach(i=>senden?MQAUS.delete(i):MQAUS.add(i)); AV=j.auswahl_version;
    msg('msgAusw',ids.length===1?(senden?'1 Wert wird gesendet':'1 Wert wird nicht mehr gesendet'):ids.length+(senden?' Werte werden gesendet':' Werte werden nicht mehr gesendet'),'ok');
  }catch(e){ msg('msgAusw','Fehler: '+e,'err'); }
  renderAll(true);
}
$('allTbl').addEventListener('change',ev=>{
  const c=ev.target; if(c.type!=='checkbox') return;
  const ids=c.classList.contains('grpchk')?gefiltert().filter(m=>m.gruppe===c.dataset.g&&!gesperrt(m)).map(m=>m.id):[c.dataset.id];
  auswahlSetzen(ids,c.checked);
});
$('btnAlleAn').onclick=()=>auswahlSetzen(gefiltert().filter(m=>!gesperrt(m)&&MQAUS.has(m.id)).map(m=>m.id),true);
$('btnAlleAus').onclick=()=>{ const ids=gefiltert().filter(m=>!gesperrt(m)&&!MQAUS.has(m.id)).map(m=>m.id);
  if(ids.length>1&&!confirm(ids.length+' angezeigte Werte nicht mehr per MQTT senden?')) return; auswahlSetzen(ids,false); };
$('fltMq').onchange=()=>renderAll(true);
const GRP={wp:'Wärmepumpe',kaelte:'Kältekreis',ww:'Warmwasser',hk:'Heizkreise',energie:'Energie',system:'System',tarif:'Stromtarif',anlage:'Anlage',raum:'Räume',solar:'Solar',lueftung:'Lüftung',pool:'Pool',signale:'Signale',meldungen:'Meldungen',berechnet:'Berechnet'};
$('flt').oninput=()=>renderAll(true);

// ---------- Verlauf ----------
const SER=[
  {i:1,c:'#a78bfa',n:'Außen',a:'t'},{i:2,c:'#f26d6d',n:'Vorlauf',a:'t'},{i:3,c:'#60a5fa',n:'Rücklauf',a:'t'},{i:4,c:'#2dd4bf',n:'Warmwasser',a:'t'},
  {i:5,c:'#4ade80',n:'Verdichter',a:'p',fill:true},{i:6,c:'#f5a524',n:'Heizstab',a:'p'},{i:7,c:'#ffc463',n:'Heizleistung',a:'p',dash:[4,4]}];
const AUS=new Set(JSON.parse(localStorageGet('wp_aus')||'[]'));
function localStorageGet(k){ try{return localStorage.getItem(k);}catch(e){return null;} }
function localStorageSet(k,v){ try{localStorage.setItem(k,v);}catch(e){} }
function legende(){ $('legend').innerHTML=SER.map(s=>`<span data-i="${s.i}" class="${AUS.has(s.i)?'aus':''}"><i style="background:${s.c}"></i>${s.n}${s.a==='p'?' (W)':''}</span>`).join('');
  $('legend').querySelectorAll('span').forEach(sp=>sp.onclick=()=>{const i=+sp.dataset.i; AUS.has(i)?AUS.delete(i):AUS.add(i); localStorageSet('wp_aus',JSON.stringify([...AUS])); legende(); drawChart();}); }
legende();
document.querySelectorAll('#rng button').forEach(b=>b.onclick=()=>{
  hours=+b.dataset.h; document.querySelectorAll('#rng button').forEach(x=>x.classList.toggle('on',x===b)); loadHist();});
async function loadHist(){ try{ const r=await fetch('api/verlauf?h='+hours,{cache:'no-store'}); HIST=(await r.json()).punkte; drawChart(); }catch(e){} }
setInterval(loadHist,60000);
function niceStep(r){ if(r<=0) return 1; const e=Math.pow(10,Math.floor(Math.log10(r))); for(const m of [1,2,2.5,5,10]) if(r<=m*e) return m*e; return 10*e; }
let geo=null;
function drawChart(){
  const cv=$('chart'), wrap=$('cw'); if(!wrap.offsetWidth) return;
  const P=HIST||[];
  const dpr=window.devicePixelRatio||1, Wd=wrap.clientWidth, H=wrap.clientHeight;
  cv.width=Wd*dpr; cv.height=H*dpr; const c=cv.getContext('2d'); c.setTransform(dpr,0,0,dpr,0,0); c.clearRect(0,0,Wd,H);
  const L=46,R=52,T=12,B=26, pw_=Wd-L-R, ph=H-T-B;
  const now=Date.now()/1000, t0=now-hours*3600;
  let tmn=1e9,tmx=-1e9,pmx=0;
  for(const p of P) for(const s of SER){ if(AUS.has(s.i)) continue; const y=p[s.i]; if(y==null) continue; if(s.a==='t'){tmn=Math.min(tmn,y);tmx=Math.max(tmx,y);} else pmx=Math.max(pmx,y); }
  if(tmn>tmx){tmn=0;tmx=50;}
  const ts=niceStep((tmx-tmn)/5||5); tmn=Math.floor(tmn/ts)*ts; tmx=Math.ceil(tmx/ts)*ts; if(tmx===tmn) tmx=tmn+ts;
  const ps=niceStep((pmx||1000)/5); const pmax=Math.max(ps,Math.ceil((pmx||1000)/ps)*ps);
  const X=t=>L+(t-t0)/(now-t0)*pw_, Yt=v=>T+ph-(v-tmn)/(tmx-tmn)*ph, Yp=v=>T+ph-v/pmax*ph;
  c.font='10px ui-monospace,Consolas,monospace'; c.textBaseline='middle'; c.lineWidth=1;
  for(let v=tmn; v<=tmx+1e-9; v+=ts){const y=Math.round(Yt(v))+.5; c.strokeStyle='#26313b'; c.beginPath(); c.moveTo(L,y); c.lineTo(L+pw_,y); c.stroke();
    c.fillStyle='#5d6b77'; c.textAlign='right'; c.fillText(nf(v,ts<1?1:0)+'°',L-6,y);}
  c.textAlign='left'; c.fillStyle='#4ade80';
  for(let i=0;i<=4;i++){ const v=pmax*i/4; c.fillText(v>=1000?nf(v/1000,1)+' kW':nf(v)+' W',L+pw_+6,Yp(v)); }
  c.fillStyle='#5d6b77'; c.textAlign='center'; c.textBaseline='top';
  const tStep=[600,1800,3600,7200,10800][[1,6,12,24,48].indexOf(hours)]||3600;
  for(let t=Math.ceil(t0/tStep)*tStep; t<=now; t+=tStep){const x=X(t);
    c.fillText(new Date(t*1000).toLocaleTimeString('de-DE',{hour:'2-digit',minute:'2-digit'}),x,T+ph+7);
    c.strokeStyle='rgba(38,49,59,.5)'; c.beginPath(); c.moveTo(x+.5,T); c.lineTo(x+.5,T+ph); c.stroke();}
  for(const s of SER){ if(AUS.has(s.i)) continue; const Y=s.a==='t'?Yt:Yp;
    if(s.fill){ c.fillStyle='rgba(74,222,128,.10)'; c.beginPath(); let st=false, lx=0;
      for(const p of P){ if(p[s.i]==null) continue; const x=X(p[0]); if(!st){c.moveTo(x,Yp(0)); st=true;} c.lineTo(x,Y(p[s.i])); lx=x; }
      if(st){ c.lineTo(lx,Yp(0)); c.closePath(); c.fill(); } }
    c.strokeStyle=s.c; c.lineWidth=1.6; c.setLineDash(s.dash||[]); c.beginPath(); let on=false, lt=0;
    for(const p of P){ const v=p[s.i]; if(v==null||p[0]-lt>200){on=false;} lt=p[0]; if(v==null) continue;
      const x=X(p[0]), y=Y(v); if(on) c.lineTo(x,y); else {c.moveTo(x,y); on=true;} }
    c.stroke(); c.setLineDash([]); }
  if(!P.length){c.fillStyle='#5d6b77'; c.textAlign='center'; c.textBaseline='middle'; c.font='12px ui-monospace,monospace'; c.fillText('Noch keine Verlaufsdaten (ein Punkt pro Minute)',L+pw_/2,T+ph/2);}
  geo={L,pw_,t0,now};
}
function tipZeigen(ev){
  if(!geo||!HIST||!HIST.length) return; const rect=$('cw').getBoundingClientRect(), x=(ev.touches?ev.touches[0].clientX:ev.clientX)-rect.left;
  const t=geo.t0+(x-geo.L)/geo.pw_*(geo.now-geo.t0); let best=null,bd=1e12;
  for(const p of HIST){const d=Math.abs(p[0]-t); if(d<bd){bd=d;best=p;}}
  const tip=$('tip'); if(!best||bd>600){tip.style.display='none';return;}
  tip.innerHTML=new Date(best[0]*1000).toLocaleTimeString('de-DE',{hour:'2-digit',minute:'2-digit'})+'<br>'+
    SER.filter(s=>!AUS.has(s.i)).map(s=>`<span style="color:${s.c}">${s.n}</span> ${s.a==='t'?(best[s.i]==null?'–':nf(best[s.i],1)+' °C'):pws(best[s.i])}`).join('<br>');
  tip.style.display='block'; tip.style.left=Math.max(0,Math.min(x+14,rect.width-170))+'px'; tip.style.top='10px';
}
$('cw').addEventListener('mousemove',tipZeigen); $('cw').addEventListener('touchstart',tipZeigen,{passive:true});
$('cw').addEventListener('mouseleave',()=>$('tip').style.display='none');
window.addEventListener('resize',()=>{drawChart(); drawEnergie();});

// ---------- Energie ----------
document.querySelectorAll('#enRng button').forEach(b=>b.onclick=()=>{ enMode=b.dataset.m; document.querySelectorAll('#enRng button').forEach(x=>x.classList.toggle('on',x===b)); drawEnergie(); enTabelle(); });
async function loadEnergie(){ try{ const r=await fetch('api/energie',{cache:'no-store'}); EN=await r.json(); renderEnergie(); }catch(e){} }
setInterval(()=>{ if($('v-en').classList.contains('on')) loadEnergie(); },60000);
function ekpi(titel,farbe,v,s){ return `<div class="panel kpi"><div class="l"><i style="background:${farbe}"></i>${titel}</div><div class="v">${v}</div><div class="s">${s||''}</div></div>`; }
function kwh(v,d=1){ return v==null?'–':nf(v,d)+'<small>kWh</small>'; }
function renderEnergie(){
  if(!EN) return; const s=EN.summen||{}; const h=s.heute||{}, g=s.gestern||{}, m=s.monat||{}, vm=s.vormonat||{}, j=s.jahr||{};
  $('enKpis').innerHTML=
    ekpi('Wärme heute','var(--amber)',kwh(h.waerme),'Strom '+(h.strom==null?'–':nf(h.strom,2)+' kWh'))+
    ekpi('AZ heute','var(--green)',h.cop==null?'–':nf(h.cop,2),'gestern '+(g.cop==null?'–':nf(g.cop,2)))+
    ekpi('Wärme Monat','var(--amber2)',kwh(m.waerme,0),'Strom '+(m.strom==null?'–':nf(m.strom,1)+' kWh'))+
    ekpi('AZ Monat','var(--teal)',m.cop==null?'–':nf(m.cop,2),'Vormonat '+(vm.cop==null?'–':nf(vm.cop,2)))+
    ekpi('JAZ 12 Monate','var(--teal2)',j.cop==null?'–':nf(j.cop,2),j.monate?('letzte '+j.monate+' Monate'):'noch keine vollen Monate')+
    ekpi('Wärme 12 Monate','var(--violet)',kwh(j.waerme,0),'Strom '+(j.strom==null?'–':nf(j.strom,0)+' kWh'));
  const q=EN.quelle==='gateway'?'Quelle: Aufzeichnungen des Gateways (Energiemonitoring der Wärmepumpe)':
    'Quelle: eigene Tageszähler aus den Energiezählern der Wärmepumpe'+(EN.gateway_ok===false?' – das Gateway liefert keine Aufzeichnungen':'')+'. Die Werte füllen sich Tag für Tag.';
  $('enQuelle').textContent=q+(EN.letzte?' · zuletzt '+new Date(EN.letzte*1000).toLocaleString('de-DE'):'');
  const z=[]; for(const m of META) if(m.gruppe==='energie'&&W(m.id)) z.push([m.label.replace('Wärmeerzeuger ','WE '),wtext(m.id)]);
  kv($('enZaehler'),z.length?z:[['Zähler','vom Gateway nicht geliefert']]);
  drawEnergie(); enTabelle();
}
function enDaten(){ if(!EN) return []; if(enMode==='mon') return EN.monate.map(x=>({k:x.monat,l:monatName(x.monat),w:x.waerme,s:x.strom,c:x.cop,x}));
  if(enMode==='std') return EN.stunden.map(x=>({k:x.stunde,l:x.stunde.slice(11)+' h',w:x.waerme,s:x.strom,c:(x.strom>0.05&&x.waerme!=null)?x.waerme/x.strom:null,x}));
  return EN.tage.map(x=>({k:x.datum,l:x.datum.slice(8)+'.'+x.datum.slice(5,7)+'.',w:x.waerme,s:x.strom,c:x.cop,x})); }
function monatName(m){ const n=['Jan','Feb','Mär','Apr','Mai','Jun','Jul','Aug','Sep','Okt','Nov','Dez']; return n[+m.slice(5)-1]+' '+m.slice(2,4); }
let egeo=null;
function drawEnergie(){
  const cv=$('echart'), wrap=$('ecw'); if(!wrap.offsetWidth) return;
  const A=enDaten();
  const dpr=window.devicePixelRatio||1, Wd=wrap.clientWidth, H=wrap.clientHeight;
  cv.width=Wd*dpr; cv.height=H*dpr; const c=cv.getContext('2d'); c.setTransform(dpr,0,0,dpr,0,0); c.clearRect(0,0,Wd,H);
  const L=52,R=40,T=12,B=28, pw_=Wd-L-R, ph=H-T-B;
  let mx=0, cmx=5; for(const a of A){ mx=Math.max(mx,a.w||0,a.s||0); if(a.c!=null) cmx=Math.max(cmx,Math.ceil(a.c)); }
  const st=niceStep((mx||1)/5), ymx=Math.max(st,Math.ceil((mx||1)/st)*st);
  const Y=v=>T+ph-v/ymx*ph, Yc=v=>T+ph-v/cmx*ph;
  c.font='10px ui-monospace,Consolas,monospace'; c.textBaseline='middle';
  for(let v=0; v<=ymx+1e-9; v+=st){ const y=Math.round(Y(v))+.5; c.strokeStyle='#26313b'; c.beginPath(); c.moveTo(L,y); c.lineTo(L+pw_,y); c.stroke();
    c.fillStyle='#5d6b77'; c.textAlign='right'; c.fillText(nf(v,st<1?1:0)+' kWh',L-6,y); }
  c.textAlign='left'; c.fillStyle='#4ade80'; for(let v=0; v<=cmx; v+=Math.max(1,Math.round(cmx/5))) c.fillText(nf(v),L+pw_+6,Yc(v));
  const n=Math.max(1,A.length), bw=pw_/n;
  A.forEach((a,i)=>{ const x=L+i*bw, w=Math.max(1,bw*0.36);
    if(a.w!=null){ c.fillStyle='#f5a524'; c.fillRect(x+bw*0.12,Y(a.w),w,T+ph-Y(a.w)); }
    if(a.s!=null){ c.fillStyle='#2dd4bf'; c.fillRect(x+bw*0.12+w+1,Y(a.s),w,T+ph-Y(a.s)); }
  });
  c.strokeStyle='#4ade80'; c.lineWidth=1.6; c.beginPath(); let on=false;
  A.forEach((a,i)=>{ const x=L+i*bw+bw/2; if(a.c==null){on=false;return;} const y=Yc(a.c); if(on) c.lineTo(x,y); else {c.moveTo(x,y); on=true;} }); c.stroke();
  c.fillStyle='#4ade80'; A.forEach((a,i)=>{ if(a.c!=null){ c.beginPath(); c.arc(L+i*bw+bw/2,Yc(a.c),2.5,0,7); c.fill(); } });
  c.fillStyle='#5d6b77'; c.textAlign='center'; c.textBaseline='top';
  const jede=Math.ceil(n/Math.max(1,Math.floor(pw_/48)));
  A.forEach((a,i)=>{ if(i%jede===0) c.fillText(a.l,L+i*bw+bw/2,T+ph+8); });
  if(!A.length){ c.textBaseline='middle'; c.font='12px ui-monospace,monospace'; c.fillText(enMode==='std'?'Keine Stundenwerte (nur mit Gateway-Aufzeichnungen)':'Noch keine Energiedaten',L+pw_/2,T+ph/2); }
  egeo={L,bw,A};
}
function etip(ev){ if(!egeo||!egeo.A.length) return; const rect=$('ecw').getBoundingClientRect(), x=(ev.touches?ev.touches[0].clientX:ev.clientX)-rect.left;
  const i=Math.floor((x-egeo.L)/egeo.bw), a=egeo.A[i], tip=$('etip'); if(!a){tip.style.display='none';return;}
  tip.innerHTML=esc(enMode==='tag'?new Date(a.k).toLocaleDateString('de-DE',{weekday:'short',day:'2-digit',month:'2-digit'}):a.l)+
    `<br><span style="color:#f5a524">Wärme</span> ${a.w==null?'–':nf(a.w,2)+' kWh'}<br><span style="color:#2dd4bf">Strom</span> ${a.s==null?'–':nf(a.s,2)+' kWh'}<br><span style="color:#4ade80">AZ</span> ${a.c==null?'–':nf(a.c,2)}`;
  tip.style.display='block'; tip.style.left=Math.max(0,Math.min(x+14,rect.width-150))+'px'; tip.style.top='10px'; }
$('ecw').addEventListener('mousemove',etip); $('ecw').addEventListener('touchstart',etip,{passive:true}); $('ecw').addEventListener('mouseleave',()=>$('etip').style.display='none');
function enTabelle(){
  const A=enDaten().slice().reverse(); const teil=A.some(a=>a.x&&(a.x.heizen_waerme!=null||a.x.ww_waerme!=null));
  let h='<tr><th>'+(enMode==='mon'?'Monat':enMode==='std'?'Stunde':'Tag')+'</th><th>Wärme</th><th>Strom</th><th>AZ</th>'+(teil?'<th>Heizen</th><th>Warmw.</th>':'')+(A.some(a=>a.x&&a.x.heizstab!=null)?'<th>Heizstab</th>':'')+'</tr>';
  const hz=A.some(a=>a.x&&a.x.heizstab!=null);
  for(const a of A){ h+=`<tr><td>${esc(enMode==='std'?a.k.slice(8,10)+'.'+a.k.slice(5,7)+'. '+a.l:a.l)}</td><td>${a.w==null?'–':nf(a.w,enMode==='mon'?0:1)}</td><td>${a.s==null?'–':nf(a.s,enMode==='mon'?0:1)}</td><td>${a.c==null?'–':nf(a.c,2)}</td>`+
    (teil?`<td>${a.x.heizen_waerme==null?'–':nf(a.x.heizen_waerme,1)}</td><td>${a.x.ww_waerme==null?'–':nf(a.x.ww_waerme,1)}</td>`:'')+(hz?`<td>${a.x.heizstab==null?'–':nf(a.x.heizstab,1)}</td>`:'')+'</tr>'; }
  $('enTab').innerHTML=A.length?h:'<tr><td class="t">Noch keine Daten</td></tr>'; $('enTabT').textContent='kWh';
}
$('btnAufz').onclick=async()=>{ msg('msgAufz','wird abgerufen …'); await post('api/aufzeichnungen',{}); setTimeout(()=>{loadEnergie(); msg('msgAufz','');},8000); };

// ---------- Einstellungen ----------
const FIELDS={gw:['host','client_name','intervall_s','langsam_s','timeout_s','signale','aufzeichnungen'],
  mq:['aktiv','host','port','benutzer','passwort','client_id','basis_topic','retain','nur_aenderungen','erzwingen_s','json_topic','signale','texte'],
  web:['port','titel']};
const SEC={gw:'gateway',mq:'mqtt',web:'web'};
let CFG=null;
async function post(url,body){ const r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}); return r.json(); }
async function loadCfg(){
  const r=await fetch('api/config',{cache:'no-store'}); const j=await r.json(); CFG=j.config;
  for(const p in FIELDS) for(const k of FIELDS[p]){const el=$('c_'+p+'_'+k), val=CFG[SEC[p]][k];
    if(el.type==='checkbox') el.checked=!!val; else el.value=(k==='passwort')?'':(val??'');}
  $('cfgPath').textContent=j.datei; tokStatus(); loadLog(); renderSetInfo();
}
function tokStatus(){ const m=CFG&&CFG.gateway.token_maske; $('tokStatus').innerHTML=m?badge('Token '+m,'ok'):badge('kein Token','warn'); }
function renderSetInfo(){ if(!D) return; const st=D.status;
  if(META.length){ const an=META.filter(sendet).length; $('mqAuswNote').innerHTML='Welche Werte gesendet werden, legst du auf der Seite <a onclick="tabZeigen(\'val\')">WERTE</a> fest – zurzeit '+an+' von '+META.length+'.'; }
  $('abfInfo').textContent=(st.ressourcen?st.ressourcen+' Ressourcen':'')+(st.letzte_erkennung?' · erkannt '+new Date(st.letzte_erkennung*1000).toLocaleString('de-DE'):'')+(st.tls_kompatibel?' · TLS-Kompatibilitätsmodus':''); }
function collect(){
  const out={}; for(const p in FIELDS){out[SEC[p]]={}; for(const k of FIELDS[p]){const el=$('c_'+p+'_'+k);
    out[SEC[p]][k]=el.type==='checkbox'?el.checked:el.type==='number'?(el.value===''?null:Number(el.value)):el.value.trim();}}
  if(!out.mqtt.passwort) delete out.mqtt.passwort; return out;
}
function msg(id,t,cls){const e=$(id); e.textContent=t; e.className='msg '+(cls||'');}
$('btnSave').onclick=async()=>{
  msg('msgSave','speichere …');
  try{ const j=await post('api/config',collect()); if(!j.ok){msg('msgSave',j.fehler||'Fehler','err');return;}
    msg('msgSave','Gespeichert.','ok');
    if(j.neuer_port && j.neuer_port!=location.port){ msg('msgSave','Gespeichert – wechsle auf Port '+j.neuer_port+' …','ok');
      setTimeout(()=>{location.href=location.protocol+'//'+location.hostname+':'+j.neuer_port+'/#set';},1500); }
    else loadCfg();
  }catch(e){msg('msgSave','Fehler: '+e,'err');}
};
$('btnSuchen').onclick=async()=>{
  msg('msgGw','suche per mDNS (ca. 3 s) …'); $('gefunden').innerHTML='';
  try{ const j=await post('api/suchen',{});
    if(!j.gefunden.length){ msg('msgGw','Nichts gefunden – bitte die IP-Adresse aus der Geräteliste des Routers eintragen.','err'); return; }
    msg('msgGw',j.gefunden.length+' gefunden – zum Übernehmen anklicken','ok');
    $('gefunden').innerHTML=j.gefunden.map(g=>`<button class="btn" data-ip="${esc(g.ip)}">${esc(g.ip)}${g.name?' · '+esc(g.name):''}</button>`).join('');
    $('gefunden').querySelectorAll('button').forEach(b=>b.onclick=()=>{ $('c_gw_host').value=b.dataset.ip; msg('msgGw','übernommen – bitte speichern bzw. Token anfordern','ok'); });
  }catch(e){ msg('msgGw','Fehler: '+e,'err'); }
};
$('btnTestGw').onclick=async()=>{ msg('msgGw','teste …');
  try{ const j=await post('api/test_gateway',{host:$('c_gw_host').value.trim()}); msg('msgGw',j.ok?j.text:'Fehlgeschlagen: '+j.fehler,j.ok?'ok':'err'); }catch(e){ msg('msgGw','Fehler: '+e,'err'); } };
$('btnToken').onclick=async()=>{
  const b=$('btnToken'); b.disabled=true; msg('msgTok','fordere Token an …');
  try{ const j=await post('api/token_anfordern',{host:$('c_gw_host').value.trim(),login:$('t_login').value.trim(),passwort:$('t_pass').value,client_name:$('c_gw_client_name').value.trim()});
    if(j.ok){ msg('msgTok','Token erhalten und gespeichert ('+j.maske+'). Die Erkennung der Werte startet jetzt.','ok'); $('t_pass').value=''; loadCfg(); }
    else msg('msgTok',j.fehler||'Fehler','err');
  }catch(e){ msg('msgTok','Fehler: '+e,'err'); } b.disabled=false; };
$('btnTokManuell').onclick=async()=>{ const t=$('t_manuell').value.trim(); if(!t) return;
  const j=await post('api/token_manuell',{token:t}); if(j.ok){ $('t_manuell').value=''; msg('msgTokListe','Token übernommen ('+j.maske+')','ok'); loadCfg(); } else msg('msgTokListe',j.fehler,'err'); };
$('btnTokListe').onclick=async()=>{ msg('msgTokListe','lade …'); $('tokTbl').innerHTML='';
  try{ const r=await fetch('api/tokens',{cache:'no-store'}); const j=await r.json();
    if(!j.ok){ msg('msgTokListe',j.fehler,'err'); return; } msg('msgTokListe',j.tokens.length+' Token(s) auf dem Gateway','ok');
    $('tokTbl').innerHTML='<tr><th>ID</th><th style="text-align:left">Client-Name</th><th>angelegt</th><th></th></tr>'+j.tokens.map(t=>`<tr><td>${esc(t.token_id)}</td><td style="text-align:left">${esc(t.client_name)}${t.token_id===j.eigene_id?' <span class="badge ok">dieses Programm</span>':''}</td><td>${t.erstellt?new Date(t.erstellt*1000).toLocaleString('de-DE'):'–'}</td><td><button class="btn dng" data-id="${esc(t.token_id)}" data-u="${esc(t.usage_type)}" data-n="${esc(t.client_name)}">Widerrufen</button></td></tr>`).join('');
    $('tokTbl').querySelectorAll('button').forEach(b=>b.onclick=async()=>{
      if(!confirm('Token „'+b.dataset.n+'“ (ID '+b.dataset.id+') auf dem Gateway widerrufen? Programme, die es nutzen, verlieren den Zugriff.')) return;
      const r2=await post('api/token_widerrufen',{token_id:b.dataset.id,usage_type:b.dataset.u});
      if(r2.ok){ if(r2.eigenes){ $('tokTbl').innerHTML=''; msg('msgTokListe','Eigenes Token widerrufen – bitte ein neues anfordern.','ok'); }
        else { await $('btnTokListe').onclick(); msg('msgTokListe','Token widerrufen.','ok'); } loadCfg(); } else msg('msgTokListe',r2.fehler,'err'); });
  }catch(e){ msg('msgTokListe','Fehler: '+e,'err'); } };
$('btnErkennen').onclick=async()=>{ await post('api/erkennen',{}); msg('msgErk','Erkennung gestartet – Fortschritt oben in der Hinweisleiste.','ok'); };
$('btnTestMq').onclick=async()=>{
  msg('msgMq','teste …'); try{ const j=await post('api/test_mqtt',collect().mqtt);
    msg('msgMq',j.ok?'Verbindung zum Broker OK':'Fehlgeschlagen: '+j.fehler,j.ok?'ok':'err');}catch(e){msg('msgMq','Fehler: '+e,'err');}
};
async function loadLog(){ try{const r=await fetch('api/log',{cache:'no-store'}); const j=await r.json(); const el=$('log');
  el.textContent=j.zeilen.join('\n')||'—'; el.scrollTop=el.scrollHeight;}catch(e){} }
setInterval(()=>{ if($('v-set').classList.contains('on')) loadLog(); },5000);

// ---------- Start ----------
loadMeta().then(()=>{ poll(); loadHist(); loadEnergie(); });
</script>
</body>
</html>
"""
