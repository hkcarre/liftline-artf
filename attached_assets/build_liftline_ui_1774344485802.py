#!/usr/bin/env python3
"""
build_liftline_ui.py
────────────────────
Writes the complete LIFTLINE-branded causal_impact.html to the
ARTF static directory.  Run whenever you update the HTML/JS below.

Usage:
    python build_liftline_ui.py
"""

import pathlib, subprocess, tempfile

STATIC = (
    pathlib.Path(__file__).resolve().parent.parent
    / "agentic-rtb-framework" / "internal" / "web" / "static"
)
DEST = STATIC / "causal_impact.html"

# ─────────────────────────────────────────────────────────────────────────────
HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>LIFTLINE — Longitudinal Incrementality Engine</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/chartjs-plugin-annotation@3.0.1/dist/chartjs-plugin-annotation.min.js"></script>
<style>
:root{
  --bg:#060a16;--panel:#0f1731;--panel2:#0c1430;--border:rgba(45,63,122,.7);
  --text:#eef3ff;--muted:#9fb1de;--cyan:#5de2ff;--green:#64f3a2;
  --amber:#ffd166;--red:#ff6b6b;--purple:#a78bfa;
}
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth}
body{font-family:'Inter','Segoe UI',Arial,sans-serif;font-size:13px;color:var(--text);line-height:1.6;min-height:100vh;
  background:radial-gradient(1200px 600px at 0% 0%,#152755 0%,transparent 60%),
             radial-gradient(900px 500px at 100% 0%,#0d3045 0%,transparent 50%),var(--bg)}
::-webkit-scrollbar{width:5px;height:5px}
::-webkit-scrollbar-track{background:var(--panel)}
::-webkit-scrollbar-thumb{background:rgba(45,63,122,.8);border-radius:3px}

/* TOP BAR */
.topbar{position:sticky;top:0;z-index:100;display:flex;align-items:center;gap:8px;flex-wrap:wrap;
  padding:10px 24px;background:rgba(6,10,22,.92);backdrop-filter:blur(16px);
  border-bottom:1px solid rgba(93,226,255,.1)}
.tb-brand{font-size:17px;font-weight:900;letter-spacing:2px;margin-right:4px;white-space:nowrap;
  background:linear-gradient(90deg,#fff 0%,var(--cyan) 60%);-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.tb-sub{font-size:9px;color:var(--muted);text-transform:uppercase;letter-spacing:1.5px;margin-right:12px;white-space:nowrap}
.tb-nav a{font-size:11px;color:var(--muted);text-decoration:none;padding:4px 9px;border-radius:6px;
  border:1px solid transparent;transition:all .2s;margin-right:2px}
.tb-nav a:hover,.tb-nav a.active{border-color:rgba(93,226,255,.3);color:var(--cyan);background:rgba(93,226,255,.06)}
.tb-right{margin-left:auto;display:flex;align-items:center;gap:10px}
.live-badge{display:flex;align-items:center;gap:4px;font-size:9px;color:var(--green);text-transform:uppercase;letter-spacing:1px}
.live-dot{width:6px;height:6px;border-radius:50%;background:var(--green);animation:ld 1.5s ease-in-out infinite}
@keyframes ld{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.3;transform:scale(.5)}}
.artf-pill{display:flex;align-items:center;gap:5px;border:1px solid rgba(167,139,250,.3);border-radius:6px;
  padding:3px 9px;font-size:9px;color:var(--purple);background:rgba(167,139,250,.05);cursor:pointer;transition:all .2s;white-space:nowrap}
.artf-pill:hover{border-color:rgba(167,139,250,.6);background:rgba(167,139,250,.12)}

/* HERO STRIP */
.hero{background:linear-gradient(135deg,#0f1731 0%,#0c1430 100%);border-bottom:1px solid var(--border);padding:24px}
.hero .container{display:flex;align-items:center;gap:28px;flex-wrap:wrap;max-width:1500px;margin:0 auto}
.hero-logo{font-size:44px;font-weight:900;letter-spacing:-2px;line-height:1;
  background:linear-gradient(135deg,#fff 0%,var(--cyan) 55%,var(--purple) 100%);
  -webkit-background-clip:text;-webkit-text-fill-color:transparent}
.hero-mid{flex:1}
.hero-tag{font-size:10px;color:var(--cyan);font-weight:700;text-transform:uppercase;letter-spacing:2px;
  display:flex;align-items:center;gap:5px;margin-bottom:3px}
.hero-tag::before{content:'▶';font-size:7px}
.hero-desc{font-size:12px;color:var(--muted);max-width:560px}
.hero-kpis{display:flex;gap:28px;flex-wrap:wrap}
.hkpi-val{font-size:26px;font-weight:900;color:var(--green);line-height:1}
.hkpi-lbl{font-size:9px;color:var(--muted);text-transform:uppercase;letter-spacing:.5px}

/* LAYOUT */
.container{max-width:1500px;margin:0 auto;padding:0 20px}
.page-wrap{padding:20px 0 48px}
.layout{display:grid;grid-template-columns:270px 1fr 310px;gap:18px;align-items:start}
@media(max-width:1280px){.layout{grid-template-columns:250px 1fr}.right-col{display:none}}
@media(max-width:860px){.layout{grid-template-columns:1fr}}

/* SIDEBAR */
.panel-hdr{font-size:9px;font-weight:700;text-transform:uppercase;letter-spacing:1.5px;color:var(--muted);
  margin-bottom:10px;padding-bottom:7px;border-bottom:1px solid var(--border);display:flex;align-items:center;gap:6px}

/* AGENT FEED */
.agent-feed{margin-bottom:18px}
.a-step{display:flex;gap:9px;padding:7px 0;border-bottom:1px solid rgba(45,63,122,.25)}
.a-step:last-child{border-bottom:none}
.a-icon{width:26px;height:26px;border-radius:7px;flex-shrink:0;display:flex;align-items:center;justify-content:center;font-size:12px}
.a-icon.d{background:rgba(93,226,255,.08);border:1px solid rgba(93,226,255,.25)}
.a-icon.c{background:rgba(167,139,250,.08);border:1px solid rgba(167,139,250,.25)}
.a-icon.p{background:rgba(100,243,162,.08);border:1px solid rgba(100,243,162,.25)}
.a-icon.g{background:rgba(255,209,102,.08);border:1px solid rgba(255,209,102,.25)}
.a-body{flex:1}
.a-name{font-size:10px;font-weight:700;margin-bottom:1px}
.a-name.d{color:var(--cyan)}.a-name.c{color:var(--purple)}.a-name.p{color:var(--green)}.a-name.g{color:var(--amber)}
.a-msg{font-size:10px;color:var(--muted);line-height:1.4}
.a-tag{display:inline-flex;align-items:center;gap:3px;font-size:8px;font-weight:700;
  text-transform:uppercase;letter-spacing:.5px;padding:2px 5px;border-radius:3px;margin-top:3px}
.tag-ok{background:rgba(100,243,162,.1);color:var(--green)}
.tag-w{background:rgba(255,209,102,.1);color:var(--amber)}
.tag-r{background:rgba(93,226,255,.1);color:var(--cyan)}

/* CAMPAIGN CARDS */
.camp-card{background:var(--panel2);border:1px solid var(--border);border-radius:9px;
  padding:11px 13px;margin-bottom:7px;cursor:pointer;transition:all .2s}
.camp-card:hover{border-color:rgba(93,226,255,.4);transform:translateX(2px)}
.camp-card.active{border-color:var(--cyan);background:rgba(93,226,255,.04);
  box-shadow:0 0 18px rgba(93,226,255,.07)}
.camp-name{font-size:11px;font-weight:700;margin-bottom:4px}
.camp-chips{display:flex;gap:5px;flex-wrap:wrap;margin-bottom:5px}
.chip{display:inline-block;padding:1px 6px;border-radius:8px;font-size:8px;font-weight:700;text-transform:uppercase;letter-spacing:.3px}
.chip-c{background:rgba(93,226,255,.08);color:var(--cyan);border:1px solid rgba(93,226,255,.2)}
.chip-g{background:rgba(45,63,122,.35);color:var(--muted);border:1px solid var(--border)}
.camp-lift{font-size:20px;font-weight:900;line-height:1}
.camp-lift.pos{color:var(--green)}.camp-lift.neg{color:var(--red)}.camp-lift.neu{color:var(--muted)}
.camp-lift small{font-size:9px;font-weight:400;color:var(--muted)}

/* KPI GRID */
.kpi-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:13px;margin-bottom:18px}
@media(max-width:680px){.kpi-grid{grid-template-columns:repeat(2,1fr)}}
.kpi-card{background:var(--panel2);border:1px solid var(--border);border-radius:9px;
  padding:14px;position:relative;overflow:hidden}
.kpi-card::before{content:'';position:absolute;top:0;left:0;right:0;height:3px}
.kpi-card.cg::before{background:linear-gradient(90deg,#10b981,var(--green))}
.kpi-card.cc::before{background:linear-gradient(90deg,#3b82f6,var(--cyan))}
.kpi-card.ca::before{background:linear-gradient(90deg,#f59e0b,var(--amber))}
.kpi-card.cp::before{background:linear-gradient(90deg,#7c3aed,var(--purple))}
.kpi-lbl{font-size:8px;font-weight:700;text-transform:uppercase;letter-spacing:1px;color:var(--muted);margin-bottom:5px}
.kpi-val{font-size:22px;font-weight:900;line-height:1}
.kpi-val.pos{color:var(--green)}.kpi-val.neg{color:var(--red)}.kpi-val.cc{color:var(--cyan)}
.kpi-sub{font-size:9px;color:var(--muted);margin-top:3px}

/* CHART CARDS */
.chart-card{background:var(--panel2);border:1px solid var(--border);border-radius:9px;padding:16px 18px;margin-bottom:16px}
.chart-hdr{display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:12px;flex-wrap:wrap;gap:8px}
.chart-title{font-size:12px;font-weight:700}
.chart-sub{font-size:10px;color:var(--muted);margin-top:2px}
.legend{display:flex;gap:12px;flex-wrap:wrap}
.leg-item{display:flex;align-items:center;gap:4px;font-size:10px;color:var(--muted)}
.leg-line{width:16px;height:2px;flex-shrink:0}
.leg-dot{width:10px;height:10px;border-radius:2px;flex-shrink:0}
.chart2{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:16px}
@media(max-width:680px){.chart2{grid-template-columns:1fr}}

/* EXTERNAL FACTORS */
.factors-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
@media(max-width:680px){.factors-grid{grid-template-columns:1fr}}
.fc{background:rgba(6,10,22,.55);border:1px solid var(--border);border-radius:8px;padding:12px}
.fc-title{font-size:9px;font-weight:700;text-transform:uppercase;letter-spacing:.8px;color:var(--muted);margin-bottom:8px}
.fc-src{font-size:8px;color:rgba(159,177,222,.35);margin-top:5px;font-style:italic}

/* ARTF BOX */
.artf-box{background:linear-gradient(135deg,rgba(167,139,250,.06),rgba(93,226,255,.03));
  border:1px solid rgba(167,139,250,.22);border-radius:9px;padding:14px 18px;margin-bottom:18px}
.artf-box-hdr{display:flex;align-items:center;gap:8px;margin-bottom:10px}
.artf-box-hdr h3{font-size:12px;font-weight:700;color:var(--purple)}
.artf-pts{display:grid;grid-template-columns:repeat(2,1fr);gap:8px}
@media(max-width:680px){.artf-pts{grid-template-columns:1fr}}
.apt{display:flex;gap:7px;background:rgba(6,10,22,.45);border-radius:7px;padding:9px 11px;border:1px solid rgba(45,63,122,.35)}
.apt-icon{font-size:15px;flex-shrink:0}
.apt-title{font-size:10px;font-weight:700}
.apt-desc{font-size:9px;color:var(--muted);margin-top:2px;line-height:1.4}

/* RIGHT PANEL */
.rp-inner{background:var(--panel2);border:1px solid var(--border);border-radius:9px;overflow:hidden;
  position:sticky;top:58px}
.rp-hdr{background:linear-gradient(135deg,rgba(100,243,162,.07),rgba(93,226,255,.04));
  border-bottom:1px solid var(--border);padding:12px 14px}
.rp-title{font-size:12px;font-weight:800}
.rp-sub{font-size:9px;color:var(--muted);margin-top:1px}
.rp-body{padding:12px 14px;max-height:calc(100vh - 180px);overflow-y:auto}
.rp-section{margin-bottom:16px}
.rp-sec-title{font-size:8px;font-weight:700;text-transform:uppercase;letter-spacing:1.5px;color:var(--muted);
  margin-bottom:8px;padding-bottom:5px;border-bottom:1px solid var(--border)}
.form-row{margin-bottom:9px}
.form-lbl{font-size:9px;color:var(--muted);font-weight:600;margin-bottom:3px;
  display:flex;justify-content:space-between}
.form-lbl span{color:var(--cyan);font-weight:700}
.form-inp,.form-sel{width:100%;background:rgba(6,10,22,.7);border:1px solid var(--border);
  border-radius:6px;color:var(--text);font-family:inherit;font-size:11px;padding:6px 9px;transition:border-color .2s}
.form-inp:focus,.form-sel:focus{outline:none;border-color:rgba(93,226,255,.5)}
.form-sel option{background:#0f1731}
.row2{display:grid;grid-template-columns:1fr 1fr;gap:7px}
input[type=range]{width:100%;accent-color:var(--cyan);cursor:pointer}
.cov-grid{display:grid;gap:3px}
.cov-item{display:flex;align-items:center;gap:7px;padding:4px 7px;border-radius:5px;
  cursor:pointer;border:1px solid var(--border);background:rgba(6,10,22,.35);transition:all .15s}
.cov-item:hover{border-color:rgba(93,226,255,.3)}
.cov-item input{accent-color:var(--cyan);cursor:pointer}
.cov-item label{font-size:10px;color:var(--muted);cursor:pointer;flex:1}
.cov-item.checked{border-color:rgba(93,226,255,.3);background:rgba(93,226,255,.03)}
.cov-item.checked label{color:var(--text)}
.rec-card{background:rgba(100,243,162,.05);border:1px solid rgba(100,243,162,.2);
  border-radius:7px;padding:11px;margin-bottom:9px}
.rec-card.hold{background:rgba(255,209,102,.05);border-color:rgba(255,209,102,.2)}
.rec-card.pause{background:rgba(255,107,107,.05);border-color:rgba(255,107,107,.2)}
.rec-action{font-size:15px;font-weight:900;color:var(--green);margin-bottom:2px}
.rec-card.hold .rec-action{color:var(--amber)}
.rec-card.pause .rec-action{color:var(--red)}
.rec-detail{font-size:10px;color:var(--muted);line-height:1.5}
.rec-conf{font-size:9px;color:var(--muted);margin-top:5px}
.conf-bar{height:3px;background:var(--border);border-radius:2px;margin-top:3px;overflow:hidden}
.conf-fill{height:100%;border-radius:2px;background:linear-gradient(90deg,#10b981,var(--green));transition:width .8s}
.conf-fill.amber{background:linear-gradient(90deg,#d97706,var(--amber))}
.btn-row{display:flex;gap:7px;margin-top:12px}
.btn{flex:1;padding:8px 6px;border-radius:6px;border:none;font-family:inherit;font-size:10px;
  font-weight:700;cursor:pointer;transition:all .2s;letter-spacing:.3px}
.btn-approve{background:linear-gradient(135deg,#10b981,var(--green));color:#000}
.btn-approve:hover{transform:translateY(-1px);box-shadow:0 4px 14px rgba(100,243,162,.3)}
.btn-modify{background:rgba(93,226,255,.08);color:var(--cyan);border:1px solid rgba(93,226,255,.25)}
.btn-modify:hover{background:rgba(93,226,255,.16)}
.btn-reject{background:rgba(255,107,107,.07);color:var(--red);border:1px solid rgba(255,107,107,.22)}
.btn-reject:hover{background:rgba(255,107,107,.14)}
.submit-msg{display:none;margin-top:9px;padding:7px 11px;border-radius:5px;
  font-size:10px;font-weight:600;text-align:center}
.submit-msg.ok{background:rgba(100,243,162,.08);color:var(--green);border:1px solid rgba(100,243,162,.2)}
.submit-msg.no{background:rgba(255,107,107,.07);color:var(--red);border:1px solid rgba(255,107,107,.2)}

/* MODAL */
.modal-overlay{display:none;position:fixed;inset:0;z-index:200;background:rgba(6,10,22,.88);
  backdrop-filter:blur(10px);align-items:center;justify-content:center}
.modal-overlay.open{display:flex}
.modal-box{background:var(--panel);border:1px solid rgba(167,139,250,.3);border-radius:12px;
  padding:26px 28px;max-width:660px;width:95%;max-height:85vh;overflow-y:auto}
.modal-close{float:right;background:none;border:none;color:var(--muted);font-size:18px;
  cursor:pointer;padding:0 0 0 12px}
.modal-close:hover{color:var(--text)}
.modal-title{font-size:17px;font-weight:800;margin-bottom:4px}
.modal-lead{font-size:11px;color:var(--muted);margin-bottom:18px;line-height:1.5}
.modal-sec{margin-bottom:16px}
.modal-sec h4{font-size:10px;font-weight:700;color:var(--cyan);text-transform:uppercase;
  letter-spacing:.8px;margin-bottom:8px;padding-left:8px;border-left:2px solid var(--cyan)}
.mtable{width:100%;border-collapse:collapse;font-size:11px}
.mtable th{text-align:left;color:var(--purple);font-size:9px;text-transform:uppercase;
  letter-spacing:.8px;padding:5px 9px;border-bottom:1px solid var(--border)}
.mtable td{padding:6px 9px;border-bottom:1px solid rgba(45,63,122,.22);color:var(--muted);vertical-align:top}
.mtable td:first-child{color:var(--text);font-weight:600;white-space:nowrap}
code{background:rgba(93,226,255,.07);color:var(--cyan);padding:1px 4px;border-radius:3px;
  font-size:10px;font-family:monospace}
.glow-line{height:1px;background:linear-gradient(90deg,transparent,rgba(93,226,255,.2),transparent);margin:6px 0}

/* LOADER */
#loader{position:fixed;inset:0;z-index:999;background:var(--bg);
  display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px}
.spinner{width:42px;height:42px;border:3px solid rgba(93,226,255,.12);
  border-top-color:var(--cyan);border-radius:50%;animation:spin .8s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
#loader .ld-brand{font-size:20px;font-weight:900;letter-spacing:3px;color:var(--cyan)}
#loader .ld-sub{font-size:10px;color:var(--muted);letter-spacing:1.5px}

/* MOBILE FAB */
.fab{display:none;position:fixed;bottom:18px;right:18px;z-index:50;
  background:linear-gradient(135deg,#10b981,var(--green));color:#000;
  border:none;border-radius:50%;width:50px;height:50px;font-size:18px;
  cursor:pointer;box-shadow:0 4px 18px rgba(100,243,162,.35);
  align-items:center;justify-content:center}
@media(max-width:1280px){.fab{display:flex}}
.right-col.mob-open{display:block!important;position:fixed;right:0;top:0;bottom:0;
  width:320px;z-index:150;overflow-y:auto;padding:20px;background:var(--bg)}

/* Period label strip */
.period-strip{display:grid;grid-template-columns:1fr 1fr;margin-bottom:4px;gap:2px}
.ps-pre{text-align:center;font-size:9px;font-weight:700;text-transform:uppercase;
  letter-spacing:.5px;padding:3px;background:rgba(93,226,255,.07);color:var(--cyan);border-radius:4px 0 0 4px}
.ps-post{text-align:center;font-size:9px;font-weight:700;text-transform:uppercase;
  letter-spacing:.5px;padding:3px;background:rgba(255,107,107,.07);color:var(--red);border-radius:0 4px 4px 0}
</style>
</head>
<body>

<!-- ── LOADER ─────────────────────────────────────────────────────────────── -->
<div id="loader">
  <div class="spinner"></div>
  <div class="ld-brand">LIFTLINE</div>
  <div class="ld-sub">Initialising Causal Agents…</div>
</div>

<!-- ── ARTF MODAL ─────────────────────────────────────────────────────────── -->
<div class="modal-overlay" id="artfModal">
  <div class="modal-box">
    <button class="modal-close" onclick="document.getElementById('artfModal').classList.remove('open')">✕</button>
    <div class="modal-title" style="color:var(--purple)">⬡ IAB Tech Lab ARTF Alignment</div>
    <div class="modal-lead">LIFTLINE is built as an <b>ARTF-compliant agent container</b>.<br>
    The IAB Tech Lab Agentic RTB Framework (v1.0) defines how autonomous agents integrate into the programmatic bidstream. Here's exactly how LIFTLINE implements it.</div>

    <div class="modal-sec">
      <h4>Architecture Mapping</h4>
      <table class="mtable">
        <tr><th>LIFTLINE Component</th><th>ARTF Concept</th><th>How it maps</th></tr>
        <tr><td>LIFTLINE Container</td><td>Agent Container</td><td>Packaged as an OCI-compliant Docker image, deployed as a sidecar into the DSP/Retail Media platform</td></tr>
        <tr><td>Data Agent + Causal Agent</td><td>Structural Agentic</td><td>Service-to-service orchestration reading from <code>fact_ab_test_daily</code> and producing mutation proposals</td></tr>
        <tr><td>Policy Agent</td><td>Intent Declaration</td><td>Budget recommendations expressed as ARTF <code>applicable_intents</code>: <code>ADJUST_DEAL_FLOOR</code>, <code>BID_SHADE</code></td></tr>
        <tr><td>Guardrail Agent</td><td>Orchestrator Constraints</td><td>CPA/ROAS thresholds enforced before any mutation is sent to the orchestrator for approval</td></tr>
        <tr><td>Advertiser Confirmation Panel</td><td>Orchestrator Approval</td><td>Human-in-the-loop: advertiser acts as the ARTF Orchestrator, reviewing and approving proposed mutations</td></tr>
        <tr><td>MCP Endpoint <code>/mcp</code></td><td>Model Context Protocol</td><td>Causal results and recommendations exposed via the ARTF MCP interface for AI-driven orchestration</td></tr>
      </table>
    </div>

    <div class="modal-sec">
      <h4>Sample ARTF Mutation Proposal (Policy Agent output)</h4>
      <pre style="background:rgba(6,10,22,.8);border:1px solid var(--border);border-radius:7px;padding:12px;font-size:10px;color:var(--cyan);overflow-x:auto;white-space:pre-wrap">{
  "id": "liftline-mutation-carrefour-20251015",
  "lifecycle": "LIFECYCLE_DSP_BID_RESPONSE",
  "originator": { "type": "TYPE_DSP", "id": "liftline-causal-agent-v1" },
  "applicable_intents": ["ADJUST_DEAL_FLOOR", "BID_SHADE"],
  "causal_evidence": {
    "pct_lift": 18.9,
    "prob_positive": 0.973,
    "ci_95": ["+12.1%", "+25.7%"]
  },
  "mutations": [{
    "intent": "ADJUST_DEAL_FLOOR",
    "op": "replace",
    "path": "BidRequest.imp[0].pmp.deals[0].bidfloor",
    "value": 11.80,
    "rationale": "Causal lift confirms 18.9% incremental ROAS. Raise floor +18% to capture value."
  }],
  "status": "PENDING_ORCHESTRATOR_APPROVAL"
}</pre>
    </div>

    <div class="modal-sec">
      <h4>Standards Compliance</h4>
      <table class="mtable">
        <tr><th>Standard</th><th>Status</th><th>Notes</th></tr>
        <tr><td>ARTF v1.0</td><td style="color:var(--green)">✓ Compliant</td><td>Agent manifest, MCP endpoint, mutation lifecycle</td></tr>
        <tr><td>OpenRTB 2.6</td><td style="color:var(--green)">✓ Compliant</td><td>Bid request/response structure for mutation proposals</td></tr>
        <tr><td>OCI Container Runtime</td><td style="color:var(--green)">✓ Compliant</td><td>Docker/Kubernetes deployable, health endpoints at <code>/health</code></td></tr>
        <tr><td>MCP (Model Context Protocol)</td><td style="color:var(--green)">✓ Compliant</td><td>Exposed at <code>/mcp</code> for LLM-driven orchestration</td></tr>
      </table>
    </div>

    <div style="text-align:center;margin-top:16px">
      <a href="https://iabtechlab.com/standards/artf/" target="_blank"
         style="color:var(--purple);font-size:11px;text-decoration:none;
         border:1px solid rgba(167,139,250,.3);padding:6px 16px;border-radius:6px;
         background:rgba(167,139,250,.06)">View Full ARTF Specification →</a>
    </div>
  </div>
</div>

<!-- ── TOPBAR ─────────────────────────────────────────────────────────────── -->
<div class="topbar">
  <span class="tb-brand">LIFTLINE</span>
  <span class="tb-sub">Longitudinal Incrementality Engine</span>
  <nav class="tb-nav">
    <a href="/">Bid Tester</a>
    <a href="/static/spec.html">ARTF Spec</a>
    <a href="/causal-impact" class="active">Causal Impact</a>
  </nav>
  <div class="tb-right">
    <div class="live-badge"><div class="live-dot"></div>Live Model</div>
    <div class="artf-pill" onclick="document.getElementById('artfModal').classList.add('open')">
      ⬡ IAB Tech Lab ARTF v1.0
    </div>
  </div>
</div>

<!-- ── HERO ───────────────────────────────────────────────────────────────── -->
<div class="hero">
  <div class="container">
    <div class="hero-logo">LIFTLINE</div>
    <div class="hero-mid">
      <div class="hero-tag">See the lift. Skip the holdout.</div>
      <div class="hero-desc">Always-on Bayesian causal inference for Retail Media A/B campaigns.
        Counterfactual revenue estimation with external signal enrichment.</div>
    </div>
    <div class="hero-kpis">
      <div><div class="hkpi-val" id="hkpi-camps">6</div><div class="hkpi-lbl">Campaigns</div></div>
      <div><div class="hkpi-val" id="hkpi-positive">—</div><div class="hkpi-lbl">Positive Lift</div></div>
      <div><div class="hkpi-val" id="hkpi-avg">—</div><div class="hkpi-lbl">Avg Lift</div></div>
    </div>
  </div>
</div>

<!-- ── MAIN LAYOUT ────────────────────────────────────────────────────────── -->
<main class="page-wrap">
<div class="container">
<div class="layout">

  <!-- LEFT: Sidebar -->
  <div class="left-col">

    <!-- Agent Activity Feed -->
    <div class="agent-feed">
      <div class="panel-hdr">🤖 Agent Activity</div>
      <div class="a-step">
        <div class="a-icon d">📊</div>
        <div class="a-body">
          <div class="a-name d">Data Agent</div>
          <div class="a-msg">Ingested 900 rows · 6 campaigns · schema validated · 3 status-change flags detected</div>
          <div class="a-tag tag-ok">✓ Complete</div>
        </div>
      </div>
      <div class="a-step">
        <div class="a-icon c">🔬</div>
        <div class="a-body">
          <div class="a-name c">Causal Agent</div>
          <div class="a-msg">BSTS fitted · 90-day pre-periods · 6 counterfactuals estimated with 95% CI</div>
          <div class="a-tag tag-ok">✓ Complete</div>
        </div>
      </div>
      <div class="a-step">
        <div class="a-icon p">💡</div>
        <div class="a-body">
          <div class="a-name p">Policy Agent</div>
          <div class="a-msg">4 scale-up · 1 hold · 1 review recommended · ARTF mutations staged</div>
          <div class="a-tag tag-ok">✓ Pending approval</div>
        </div>
      </div>
      <div class="a-step">
        <div class="a-icon g">🛡</div>
        <div class="a-body">
          <div class="a-name g">Guardrail Agent</div>
          <div class="a-msg">CPA within limits ✓ · ROAS floor maintained ✓ · 1 weekend volatility warning</div>
          <div class="a-tag tag-w">⚠ 1 Warning</div>
        </div>
      </div>
    </div>

    <!-- Campaign List -->
    <div class="panel-hdr">📁 Campaigns</div>
    <div id="camp-list"></div>

  </div><!-- /left-col -->

  <!-- CENTER: Charts -->
  <div class="center-col">

    <!-- ARTF alignment -->
    <div class="artf-box">
      <div class="artf-box-hdr">
        <span style="font-size:18px">⬡</span>
        <h3>ARTF-Compliant Measurement Agent — IAB Tech Lab</h3>
        <button onclick="document.getElementById('artfModal').classList.add('open')"
          style="margin-left:auto;background:rgba(167,139,250,.08);border:1px solid rgba(167,139,250,.28);
          color:var(--purple);border-radius:5px;padding:3px 9px;font-size:10px;font-weight:700;
          cursor:pointer;font-family:inherit">Details →</button>
      </div>
      <div class="artf-pts">
        <div class="apt"><div class="apt-icon">📦</div>
          <div><div class="apt-title">Container Agent</div>
          <div class="apt-desc">Deployed as OCI sidecar into DSP/Retail Media infrastructure per ARTF spec</div></div>
        </div>
        <div class="apt"><div class="apt-icon">🎯</div>
          <div><div class="apt-title">Intent Declarations</div>
          <div class="apt-desc">Recommendations expressed as <code>ADJUST_DEAL_FLOOR</code> &amp; <code>BID_SHADE</code> mutations</div></div>
        </div>
        <div class="apt"><div class="apt-icon">🔗</div>
          <div><div class="apt-title">MCP Interface</div>
          <div class="apt-desc">Results exposed at <code>/mcp</code> for LLM-driven orchestration per ARTF MCP protocol</div></div>
        </div>
        <div class="apt"><div class="apt-icon">✔</div>
          <div><div class="apt-title">Orchestrator Approval</div>
          <div class="apt-desc">Advertiser acts as ARTF orchestrator — approves mutations before bid-floor changes apply</div></div>
        </div>
      </div>
    </div>

    <!-- KPI Strip -->
    <div class="kpi-grid">
      <div class="kpi-card cg">
        <div class="kpi-lbl">Total Incremental Revenue</div>
        <div class="kpi-val pos" id="kpi-incr">—</div>
        <div class="kpi-sub" id="kpi-cur">—</div>
      </div>
      <div class="kpi-card cc">
        <div class="kpi-lbl">% Incremental Lift</div>
        <div class="kpi-val cc" id="kpi-lift">—</div>
        <div class="kpi-sub">vs counterfactual</div>
      </div>
      <div class="kpi-card ca">
        <div class="kpi-lbl">Avg Daily Lift</div>
        <div class="kpi-val pos" id="kpi-daily">—</div>
        <div class="kpi-sub" id="kpi-daily-sub">over post-period</div>
      </div>
      <div class="kpi-card cp">
        <div class="kpi-lbl">Prob. Positive Effect</div>
        <div class="kpi-val cc" id="kpi-prob">—</div>
        <div class="kpi-sub">posterior tail prob.</div>
      </div>
    </div>

    <!-- Time series chart -->
    <div class="chart-card">
      <div class="chart-hdr">
        <div>
          <div class="chart-title">Revenue Time Series — Actual vs Counterfactual</div>
          <div class="chart-sub">Vertical line = A/B test start. Shaded band = 95% credible interval.</div>
        </div>
        <div class="legend">
          <div class="leg-item"><div class="leg-line" style="background:var(--red)"></div>Actual</div>
          <div class="leg-item"><div class="leg-line" style="background:var(--cyan);border-top:2px dashed var(--cyan);height:0"></div>Counterfactual</div>
          <div class="leg-item"><div class="leg-dot" style="background:rgba(93,226,255,.15);border:1px solid var(--cyan)"></div>95% CI</div>
        </div>
      </div>
      <canvas id="chartTS" height="280"></canvas>
    </div>

    <!-- Pointwise + Cumulative -->
    <div class="chart2">
      <div class="chart-card" style="margin-bottom:0">
        <div class="chart-hdr">
          <div><div class="chart-title">Daily Pointwise Effect</div>
          <div class="chart-sub">Actual − Counterfactual per day</div></div>
        </div>
        <canvas id="chartPW" height="200"></canvas>
      </div>
      <div class="chart-card" style="margin-bottom:0">
        <div class="chart-hdr">
          <div><div class="chart-title">Cumulative Incremental Revenue</div>
          <div class="chart-sub">Running total with 95% CI</div></div>
        </div>
        <canvas id="chartCUM" height="200"></canvas>
      </div>
    </div>

    <!-- External factors -->
    <div class="chart-card" style="margin-top:16px">
      <div class="chart-hdr">
        <div><div class="chart-title">External Enrichment Signals</div>
        <div class="chart-sub">Publicly available covariates absorbed into counterfactual — removes seasonal/macro confounds</div></div>
      </div>
      <div class="factors-grid">
        <div class="fc">
          <div class="fc-title">☁️ Weather (Temp + Precipitation)</div>
          <canvas id="chartW" height="110"></canvas>
          <div class="fc-src">Source: open-meteo.com — free, no API key</div>
        </div>
        <div class="fc">
          <div class="fc-title">📈 Consumer Confidence (OECD CCI)</div>
          <canvas id="chartCCI" height="110"></canvas>
          <div class="fc-src">Source: stats.oecd.org — monthly</div>
        </div>
        <div class="fc">
          <div class="fc-title">🔍 Category Demand (Google Trends)</div>
          <canvas id="chartGT" height="110"></canvas>
          <div class="fc-src">Source: trends.google.com / pytrends</div>
        </div>
      </div>
    </div>

  </div><!-- /center-col -->

  <!-- RIGHT: Advertiser Confirmation Panel -->
  <div class="right-col" id="rightCol">
    <div class="rp-inner">
      <div class="rp-hdr">
        <div class="rp-title">✍ Advertiser Confirmation</div>
        <div class="rp-sub">Review &amp; approve the agent's analysis configuration and recommendation</div>
      </div>
      <div class="rp-body">

        <!-- Section 1: Campaign Setup -->
        <div class="rp-section">
          <div class="rp-sec-title">1 · Campaign Setup</div>
          <div class="form-row">
            <div class="form-lbl">Campaign <span id="rp-camp-id">—</span></div>
            <select class="form-sel" id="rp-camp-sel" onchange="selectCampaignByIdx(this.value)"></select>
          </div>
          <div class="row2">
            <div class="form-row">
              <div class="form-lbl">Pre-period (days) <span id="rp-pre-val">90</span></div>
              <input type="range" id="rp-pre" min="14" max="180" value="90"
                oninput="document.getElementById('rp-pre-val').textContent=this.value">
            </div>
            <div class="form-row">
              <div class="form-lbl">Post-period (days) <span id="rp-post-val">60</span></div>
              <input type="range" id="rp-post" min="7" max="120" value="60"
                oninput="document.getElementById('rp-post-val').textContent=this.value">
            </div>
          </div>
          <div class="form-row">
            <div class="form-lbl">Y-Metric (outcome)</div>
            <select class="form-sel" id="rp-metric">
              <option value="sale_amount_total" selected>sale_amount_total (Revenue)</option>
              <option value="nb_order">nb_order (Order Count)</option>
              <option value="nb_click">nb_click (Clicks)</option>
              <option value="conversion_rate">conversion_rate</option>
            </select>
          </div>
          <div class="form-row">
            <div class="form-lbl">Confidence Level <span id="rp-ci-val">95%</span></div>
            <input type="range" id="rp-ci" min="80" max="99" value="95"
              oninput="document.getElementById('rp-ci-val').textContent=this.value+'%'">
          </div>
        </div>

        <div class="glow-line"></div>

        <!-- Section 2: Covariates -->
        <div class="rp-section">
          <div class="rp-sec-title">2 · Model Covariates</div>
          <div class="cov-grid" id="cov-grid">
            <div class="cov-item checked">
              <input type="checkbox" id="cov-temp" checked>
              <label for="cov-temp">🌡 Temperature</label>
            </div>
            <div class="cov-item checked">
              <input type="checkbox" id="cov-cci" checked>
              <label for="cov-cci">📈 Consumer Confidence</label>
            </div>
            <div class="cov-item checked">
              <input type="checkbox" id="cov-trends" checked>
              <label for="cov-trends">🔍 Google Trends</label>
            </div>
            <div class="cov-item checked">
              <input type="checkbox" id="cov-hol" checked>
              <label for="cov-hol">📅 Holiday flags</label>
            </div>
            <div class="cov-item">
              <input type="checkbox" id="cov-rsy">
              <label for="cov-rsy">🏪 Retail Sales YoY</label>
            </div>
            <div class="cov-item">
              <input type="checkbox" id="cov-oos">
              <label for="cov-oos">📦 Out-of-stock rate</label>
            </div>
            <div class="cov-item">
              <input type="checkbox" id="cov-promo">
              <label for="cov-promo">🏷 Retailer promo flag</label>
            </div>
            <div class="cov-item">
              <input type="checkbox" id="cov-budget">
              <label for="cov-budget">💰 Budget utilisation</label>
            </div>
          </div>
        </div>

        <div class="glow-line"></div>

        <!-- Section 3: Agent Recommendation -->
        <div class="rp-section">
          <div class="rp-sec-title">3 · Agent Recommendation (Policy Agent)</div>
          <div id="rec-card-wrap"></div>

          <div class="form-row">
            <div class="form-lbl">Budget adjustment override</div>
            <div style="display:flex;gap:6px;align-items:center">
              <input type="number" class="form-inp" id="rp-budget-adj" placeholder="e.g. +15"
                style="width:70px;text-align:center">
              <span style="font-size:10px;color:var(--muted)">% vs current</span>
            </div>
          </div>
          <div class="form-row">
            <div class="form-lbl">Notes for audit trail</div>
            <textarea class="form-inp" id="rp-notes" rows="2"
              placeholder="Reason for approval / modification…"
              style="resize:vertical;font-size:11px"></textarea>
          </div>
        </div>

        <div class="glow-line"></div>

        <!-- Section 4: Actions -->
        <div class="rp-section">
          <div class="rp-sec-title">4 · Submit to ARTF Orchestrator</div>
          <div style="font-size:9px;color:var(--muted);margin-bottom:8px">
            Your decision will be logged as an ARTF orchestrator approval event and
            applied to the next bid cycle via the <code>ADJUST_DEAL_FLOOR</code> mutation.
          </div>
          <div class="btn-row">
            <button class="btn btn-approve" onclick="submitDecision('approve')">✓ Approve</button>
            <button class="btn btn-modify"  onclick="submitDecision('modify')">✎ Modify</button>
            <button class="btn btn-reject"  onclick="submitDecision('reject')">✕ Reject</button>
          </div>
          <div class="submit-msg" id="submit-msg"></div>
        </div>

      </div><!-- /rp-body -->
    </div>
  </div><!-- /right-col -->

</div><!-- /layout -->
</div><!-- /container -->
</main>

<!-- Mobile FAB -->
<button class="fab" id="fab" onclick="toggleRightPanel()">✍</button>

<!-- ── JAVASCRIPT ─────────────────────────────────────────────────────────── -->
<script>
/* ─────────────────────────────────────────────────────────────────────────────
   LIFTLINE — Longitudinal Incrementality Engine
   Causal Impact Dashboard — ARTF-compliant agent output viewer
   ───────────────────────────────────────────────────────────────────────────── */

let DATA = null, activeIdx = 0, charts = {};

const fmtCcy = (n, cur) => new Intl.NumberFormat('en-GB', {
  style: 'currency', currency: cur || 'EUR', maximumFractionDigits: 0
}).format(n);
const fmtPct = n => (n >= 0 ? '+' : '') + n.toFixed(1) + '%';
const fmtProb = p => (p * 100).toFixed(0) + '%';

// ── Fetch ────────────────────────────────────────────────────────────────────
fetch('/static/causal_impact_data.json')
  .then(r => { if (!r.ok) throw new Error(r.status); return r.json(); })
  .then(d => {
    DATA = d;
    buildHeroStats();
    buildSidebar();
    buildRPSelect();
    selectCampaignByIdx(0);
    document.getElementById('loader').style.display = 'none';
  })
  .catch(err => {
    document.getElementById('loader').innerHTML =
      '<div style="color:var(--red);font-size:16px">⚠ Could not load causal_impact_data.json</div>' +
      '<div style="margin-top:8px;color:var(--muted);font-size:11px">Run <code>python generate_synthetic_data.py</code> first</div>';
  });

// ── Hero stats ────────────────────────────────────────────────────────────────
function buildHeroStats() {
  const lifts = DATA.campaigns.map(c => c.causal_impact_summary.pct_lift);
  const pos   = lifts.filter(l => l > 2).length;
  const avg   = lifts.reduce((a, b) => a + b, 0) / lifts.length;
  document.getElementById('hkpi-positive').textContent = pos + '/' + DATA.campaigns.length;
  document.getElementById('hkpi-avg').textContent       = fmtPct(avg);
}

// ── Sidebar ──────────────────────────────────────────────────────────────────
function buildSidebar() {
  const list = document.getElementById('camp-list');
  DATA.campaigns.forEach((c, i) => {
    const s   = c.causal_impact_summary;
    const cls = s.pct_lift > 2 ? 'pos' : (s.pct_lift < -2 ? 'neg' : 'neu');
    const rec = recommendationFor(c);
    const el  = document.createElement('div');
    el.className = 'camp-card' + (i === 0 ? ' active' : '');
    el.innerHTML = `
      <div class="camp-name">${c.meta.campaign_name}</div>
      <div class="camp-chips">
        <span class="chip chip-c">${c.meta.category}</span>
        <span class="chip chip-g">${c.meta.country}</span>
      </div>
      <div class="camp-lift ${cls}">${fmtPct(s.pct_lift)} <small>lift</small></div>`;
    el.addEventListener('click', () => selectCampaignByIdx(i));
    list.appendChild(el);
  });
}

// ── Right-panel campaign selector ─────────────────────────────────────────────
function buildRPSelect() {
  const sel = document.getElementById('rp-camp-sel');
  DATA.campaigns.forEach((c, i) => {
    const o = document.createElement('option');
    o.value = i;
    o.textContent = c.meta.campaign_name;
    sel.appendChild(o);
  });
}

// ── Recommendation logic ──────────────────────────────────────────────────────
function recommendationFor(camp) {
  const s = camp.causal_impact_summary;
  if (s.pct_lift > 10 && s.prob_positive_effect > 0.9)
    return { type: 'scale', label: 'Scale Up Budget +' + Math.round(s.pct_lift * 0.6) + '%',
      detail: `Causal lift ${fmtPct(s.pct_lift)} with ${fmtProb(s.prob_positive_effect)} confidence.
Expected incremental: ${fmtCcy(s.total_incremental, camp.meta.retailer_currency || 'EUR')}.
Propose ARTF mutation: ADJUST_DEAL_FLOOR +${Math.round(s.pct_lift * 0.5)}%.`, conf: s.prob_positive_effect };
  if (s.pct_lift > 3)
    return { type: 'scale', label: 'Increase Budget +' + Math.round(s.pct_lift * 0.4) + '%',
      detail: `Moderate positive lift detected. Increase budget cautiously pending pre-period variance check.`, conf: s.prob_positive_effect };
  if (s.pct_lift < -2)
    return { type: 'pause', label: 'Review Campaign',
      detail: `Negative measured lift (${fmtPct(s.pct_lift)}). Possible confounds: check OOS rate, competitor promotions, or ad fatigue before pausing.`, conf: 1 - s.prob_positive_effect };
  return { type: 'hold', label: 'Hold — Monitor',
    detail: `Lift near zero (${fmtPct(s.pct_lift)}). Insufficient signal to recommend action. Extend post-period.`, conf: 0.5 };
}

// ── Select campaign ───────────────────────────────────────────────────────────
function selectCampaignByIdx(idx) {
  activeIdx = parseInt(idx);
  document.querySelectorAll('.camp-card').forEach((c, i) => c.classList.toggle('active', i === activeIdx));
  document.getElementById('rp-camp-sel').value = activeIdx;
  const camp = DATA.campaigns[activeIdx];
  document.getElementById('rp-camp-id').textContent = '#' + camp.meta.campaign_id;
  updateKPIs(camp);
  renderTS(camp);
  renderPW(camp);
  renderCUM(camp);
  renderExternal(camp);
  renderRecCard(camp);
  document.getElementById('submit-msg').style.display = 'none';
}

// ── KPIs ──────────────────────────────────────────────────────────────────────
function updateKPIs(camp) {
  const s   = camp.causal_impact_summary;
  const cur = camp.meta.retailer_currency || 'EUR';
  const lp  = s.pct_lift >= 0;
  const el  = (id, val, cls) => { const e = document.getElementById(id); e.textContent = val; e.className = 'kpi-val ' + cls; };
  el('kpi-incr',  fmtCcy(s.total_incremental, cur), lp ? 'pos' : 'neg');
  el('kpi-lift',  fmtPct(s.pct_lift),               lp ? 'cc'  : 'neg');
  el('kpi-daily', fmtCcy(s.avg_daily_lift, cur),     lp ? 'pos' : 'neg');
  el('kpi-prob',  fmtProb(s.prob_positive_effect),   'cc');
  document.getElementById('kpi-cur').textContent = cur + ' cumulative';
}

// ── Recommendation card ───────────────────────────────────────────────────────
function renderRecCard(camp) {
  const rec = recommendationFor(camp);
  const typeMap = { scale: '', hold: 'hold', pause: 'pause' };
  const pct = Math.round(rec.conf * 100);
  document.getElementById('rec-card-wrap').innerHTML = `
    <div class="rec-card ${typeMap[rec.type]}">
      <div class="rec-action">${rec.label}</div>
      <div class="rec-detail">${rec.detail.replace(/\n/g,'<br>')}</div>
      <div class="rec-conf">Agent confidence: ${pct}%
        <div class="conf-bar"><div class="conf-fill ${rec.type === 'hold' ? 'amber' : ''}" style="width:${pct}%"></div></div>
      </div>
    </div>`;
}

// ── Submit decision ───────────────────────────────────────────────────────────
function submitDecision(action) {
  const msg  = document.getElementById('submit-msg');
  const camp = DATA.campaigns[activeIdx];
  const note = document.getElementById('rp-notes').value.trim();
  const adj  = document.getElementById('rp-budget-adj').value;
  const ts   = new Date().toISOString();
  console.log('[LIFTLINE ARTF Orchestrator Decision]', {
    timestamp: ts, campaign_id: camp.meta.campaign_id,
    campaign_name: camp.meta.campaign_name,
    action, budget_adj_pct: adj || 'agent-recommended',
    confidence_threshold: document.getElementById('rp-ci').value + '%',
    covariates: [...document.querySelectorAll('#cov-grid input:checked')].map(e => e.id),
    notes: note, artf_mutation: action === 'approve' ? 'ADJUST_DEAL_FLOOR' : 'NONE',
  });
  if (action === 'approve') {
    msg.className = 'submit-msg ok';
    msg.textContent = '✓ Approved — ARTF mutation queued for next bid cycle';
  } else if (action === 'reject') {
    msg.className = 'submit-msg no';
    msg.textContent = '✕ Rejected — campaign remains unchanged';
  } else {
    msg.className = 'submit-msg ok';
    msg.textContent = '✎ Modification logged — awaiting re-analysis';
  }
  msg.style.display = 'block';
}

// ── Chart helpers ─────────────────────────────────────────────────────────────
function kill(id) { if (charts[id]) { charts[id].destroy(); delete charts[id]; } }
function splitRows(camp) {
  return {
    pre:  camp.rows.filter(r => r.data_source === 'pre_ab'),
    post: camp.rows.filter(r => r.data_source === 'ab_test'),
  };
}

const chartDefaults = { responsive: true, animation: { duration: 400 },
  plugins: { legend: { display: false } } };

const currencyTick = (camp) => v =>
  new Intl.NumberFormat('en-GB', { style:'currency', currency: camp.meta.retailer_currency || 'EUR',
    notation:'compact', maximumFractionDigits:1 }).format(v);

const gridColor = 'rgba(45,63,122,.3)';
const xTick = { color:'#9fb1de', font:{ size:9 } };
const yTick = { color:'#9fb1de', font:{ size:9 } };

// ── Time series ──────────────────────────────────────────────────────────────
function renderTS(camp) {
  kill('ts');
  const { pre, post } = splitRows(camp);
  const labels = [...pre.map(r => r.event_ts), ...post.map(r => r.event_ts)];
  const actual = [...pre.map(r => r.pre_sale_amount), ...post.map(r => r.sale_amount_total)];
  const cf     = [...pre.map(() => null), ...post.map(r => r.counterfactual)];
  const ciU    = [...pre.map(() => null), ...post.map(r => r.ci_upper)];
  const ciL    = [...pre.map(() => null), ...post.map(r => r.ci_lower)];
  const spIdx  = pre.length;
  const ctx    = document.getElementById('chartTS').getContext('2d');
  charts['ts'] = new Chart(ctx, {
    type: 'line',
    data: { labels, datasets: [
      { label:'CI Upper', data:ciU, borderColor:'transparent', backgroundColor:'rgba(93,226,255,.10)', fill:'+1', pointRadius:0, tension:.3, order:4 },
      { label:'CI Lower', data:ciL, borderColor:'transparent', fill:false, pointRadius:0, tension:.3, order:5 },
      { label:'Counterfactual', data:cf, borderColor:var_cyan, borderDash:[7,4], borderWidth:2, backgroundColor:'transparent', pointRadius:0, tension:.3, order:2 },
      { label:'Actual', data:actual, borderColor:var_red, borderWidth:2.5, backgroundColor:'transparent', pointRadius:0, tension:.2, order:1 },
    ]},
    options: { ...chartDefaults,
      interaction:{ mode:'index', intersect:false },
      plugins:{ ...chartDefaults.plugins,
        tooltip:{ callbacks:{ label: ctx => {
          if (ctx.dataset.label.startsWith('CI')) return null;
          return ctx.dataset.label + ': ' + fmtCcy(ctx.raw, camp.meta.retailer_currency||'EUR');
        }}},
        annotation:{ annotations:{
          split:{ type:'line', xMin:spIdx-.5, xMax:spIdx-.5,
            borderColor:'rgba(255,255,255,.4)', borderWidth:1.5, borderDash:[5,3],
            label:{ display:true, content:'A/B Start '+camp.meta.ab_start_date,
              position:'start', backgroundColor:'rgba(6,10,22,.85)', color:'#eef3ff',
              font:{ size:10, weight:'600' }, padding:{x:7,y:3}, yAdjust:-8 }}
        }}
      },
      scales:{
        x:{ ticks:{ ...xTick, maxTicksLimit:10, maxRotation:0 }, grid:{ display:false }},
        y:{ ticks:{ ...yTick, callback: currencyTick(camp) }, grid:{ color:gridColor }}
      }
    }
  });
}

// ── Pointwise ────────────────────────────────────────────────────────────────
function renderPW(camp) {
  kill('pw');
  const { post } = splitRows(camp);
  const vals = post.map(r => r.pointwise_effect);
  const ctx = document.getElementById('chartPW').getContext('2d');
  charts['pw'] = new Chart(ctx, {
    type:'bar', data:{ labels:post.map(r=>r.event_ts), datasets:[{
      data:vals,
      backgroundColor:vals.map(v => v>=0?'rgba(100,243,162,.65)':'rgba(255,107,107,.65)'),
      borderRadius:2
    }]},
    options:{ ...chartDefaults,
      plugins:{ ...chartDefaults.plugins, tooltip:{ callbacks:{
        label:ctx=>fmtCcy(ctx.raw,camp.meta.retailer_currency||'EUR')
      }}},
      scales:{
        x:{ ticks:{ ...xTick, maxTicksLimit:8 }, grid:{ display:false }},
        y:{ ticks:{ ...yTick, callback:currencyTick(camp) }, grid:{ color:gridColor }}
      }
    }
  });
}

// ── Cumulative ───────────────────────────────────────────────────────────────
function renderCUM(camp) {
  kill('cum');
  const { post } = splitRows(camp);
  const cum   = post.map(r => r.cumulative_effect);
  const ctx   = document.getElementById('chartCUM').getContext('2d');
  charts['cum'] = new Chart(ctx, {
    type:'line', data:{ labels:post.map(r=>r.event_ts), datasets:[{
      data:cum, borderColor:var_green, borderWidth:2.5,
      backgroundColor:'rgba(100,243,162,.06)', fill:'origin',
      pointRadius:0, tension:.3
    }]},
    options:{ ...chartDefaults,
      plugins:{ ...chartDefaults.plugins, tooltip:{ callbacks:{
        label:ctx=>'Cumulative: '+fmtCcy(ctx.raw,camp.meta.retailer_currency||'EUR')
      }}},
      scales:{
        x:{ ticks:{ ...xTick, maxTicksLimit:8 }, grid:{ display:false }},
        y:{ ticks:{ ...yTick, callback:currencyTick(camp) }, grid:{ color:gridColor }}
      }
    }
  });
}

// ── External factors ─────────────────────────────────────────────────────────
function renderExternal(camp) {
  const rows  = camp.rows;
  const lbls  = rows.map(r => r.event_ts);
  const nPre  = rows.filter(r => r.data_source==='pre_ab').length;
  const ann   = { split:{ type:'line', xMin:nPre-.5, xMax:nPre-.5,
    borderColor:'rgba(255,255,255,.2)', borderWidth:1, borderDash:[3,3] }};
  const mini = { responsive:true, animation:false,
    plugins:{ legend:{ display:false }, annotation:{ annotations:ann }},
    scales:{ x:{ ticks:{ ...xTick, maxTicksLimit:5, font:{size:8} }, grid:{ display:false }},
             y:{ ticks:{ ...yTick, maxTicksLimit:4, font:{size:8} }, grid:{ color:gridColor }}}};

  kill('w');
  const wCtx = document.getElementById('chartW').getContext('2d');
  charts['w'] = new Chart(wCtx, { type:'line', data:{ labels:lbls, datasets:[
    { data:rows.map(r=>r.temperature_celsius), borderColor:var_red, borderWidth:1.5, pointRadius:0, tension:.3, yAxisID:'yT' },
    { data:rows.map(r=>r.precipitation_mm), type:'bar', backgroundColor:'rgba(93,226,255,.35)', yAxisID:'yP' }
  ]}, options:{ ...mini, scales:{
    x:mini.scales.x,
    yT:{ position:'left',  ticks:{ ...yTick, maxTicksLimit:4, font:{size:8} }, grid:{display:false}, title:{display:true,text:'°C',color:'#9fb1de',font:{size:8}} },
    yP:{ position:'right', ticks:{ ...yTick, maxTicksLimit:3, font:{size:8} }, grid:{display:false}, title:{display:true,text:'mm',color:'#9fb1de',font:{size:8}} }
  }}});

  kill('cci');
  const cCtx = document.getElementById('chartCCI').getContext('2d');
  charts['cci'] = new Chart(cCtx, { type:'line', data:{ labels:lbls, datasets:[
    { data:rows.map(r=>r.consumer_confidence_index), borderColor:var_purple, borderWidth:1.5, pointRadius:0, tension:.4, fill:false }
  ]}, options:{ ...mini, scales:{ x:mini.scales.x, y:{ ...mini.scales.y, suggestedMin:95, suggestedMax:105 }}}});

  kill('gt');
  const gCtx = document.getElementById('chartGT').getContext('2d');
  charts['gt'] = new Chart(gCtx, { type:'line', data:{ labels:lbls, datasets:[
    { data:rows.map(r=>r.google_trends_idx), borderColor:var_amber, borderWidth:1.5,
      backgroundColor:'rgba(255,209,102,.07)', fill:true, pointRadius:0, tension:.4 }
  ]}, options:{ ...mini, scales:{ x:mini.scales.x, y:{ ...mini.scales.y, suggestedMin:0, suggestedMax:100 }}}});
}

// ── Covariate checkboxes ─────────────────────────────────────────────────────
document.querySelectorAll('.cov-item input').forEach(cb => {
  cb.addEventListener('change', () => {
    cb.closest('.cov-item').classList.toggle('checked', cb.checked);
  });
});

// ── Mobile panel toggle ───────────────────────────────────────────────────────
function toggleRightPanel() {
  document.getElementById('rightCol').classList.toggle('mob-open');
}

// ── CSS variable values for Chart.js (cannot read CSS vars directly) ──────────
const var_cyan   = '#5de2ff';
const var_green  = '#64f3a2';
const var_amber  = '#ffd166';
const var_red    = '#ff6b6b';
const var_purple = '#a78bfa';
</script>
</body>
</html>"""
# ─────────────────────────────────────────────────────────────────────────────

tmp = pathlib.Path(tempfile.gettempdir()) / "causal_impact.html"
tmp.write_text(HTML, encoding="utf-8")

result = subprocess.run(
    ["powershell", "-Command",
     f'Copy-Item -Path "{tmp}" -Destination "{DEST}" -Force'],
    capture_output=True, text=True,
)
if result.returncode == 0:
    print(f"✓ Written: {DEST}  ({DEST.stat().st_size // 1024} KB)")
else:
    print(f"✗ {result.stderr.strip()}")
    print(f"  File at: {tmp}")
