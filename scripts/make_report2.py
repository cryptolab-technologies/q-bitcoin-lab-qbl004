import json,os
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image
import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
dos=json.load(open(R+"/results/dos_model.json"));m={x["scheme"].replace(" (hypothetical PQ leaf)",""):x for x in json.load(open(R+"/results/txsize_model.json"))}
pick=["P2TR key-path (Schnorr) now","LMS_SHA256_H5_W8","Falcon-512","ML-DSA-44","MAYO-1","SLH_DSA_PURE_SHA2_128S","SLH_DSA_PURE_SHA2_256F"]
rows=[m[p] for p in pick]; labels=[p.replace(" now","") for p in pick]
fig,ax=plt.subplots(figsize=(7,3.2));y=list(range(len(rows)))
ax.barh(y,[x["weight"] for x in rows],color="#3b6ea5");ax.set_yticks(y);ax.set_yticklabels(labels,fontsize=7);ax.invert_yaxis()
ax.set_xlabel("tx weight, 1-in 2-out (WU, MODEL); same order as table below");plt.tight_layout();plt.savefig("/tmp/wt.png",dpi=150)
S=getSampleStyleSheet();B=ParagraphStyle("b",parent=S["BodyText"],fontSize=8.5,leading=11);H=ParagraphStyle("h",parent=S["Heading2"],fontSize=11.5,spaceBefore=6);T=ParagraphStyle("t",parent=S["Title"],fontSize=16)
P=lambda x:Paragraph(x,B)
def tbl(d,cw):
    t=Table(d,colWidths=cw,repeatRows=1);t.setStyle(TableStyle([("FONTSIZE",(0,0),(-1,-1),7.5),("BACKGROUND",(0,0),(-1,0),colors.HexColor("#dde6f0")),("GRID",(0,0),(-1,-1),0.3,colors.grey)]));return t
bb={r["alg"]:r for r in json.load(open(R+"/results/bench_pq.json"))["results"]}
sel=["ML-DSA-44","Falcon-512","SLH_DSA_PURE_SHA2_128S","MAYO-1","XMSS-SHA2_10_256","LMS_SHA256_H5_W4","LMS_SHA256_H10_W8","LMS_SHA256_H15_W4"]
d=[["Algorithm","sig B","sign us","verify us"]]+[[a,bb[a]["sig_bytes"],"%.0f"%bb[a]["sign_us_median"],"%.1f"%bb[a]["verify_us_median"]] for a in sel]+[["ECDSA libsecp256k1",64,"28.6","31.6"],["Schnorr libsecp256k1",64,"20.5","32.7"]]
dd=[["Scheme","weight WU","max/block","verify us","block verify ms"]]+[[r["scheme"],r["weight_wu"],r["max_txs_per_block"],r["verify_us"],r["block_verify_ms"]] for r in dos if r["scheme"] in ("ML-DSA-44","Falcon-512","SLH_DSA_PURE_SHA2_128S","MAYO-1","LMS_SHA256_H5_W8","XMSS-SHA2_10_256") or r["scheme"].startswith("P2TR")]
td=[["Scheme","weight WU","x P2TR key-path"]]+[[l,x["weight"],x["x_vs_p2tr_keypath"]] for l,x in zip(labels,rows)]
el=[Paragraph("QBL-004 Division C, cycle 2: PQ signature engineering",T),P("Crypto Lab Technologies. 10 Dec 2026. Local only: nothing pushed or published, no spending, synthetic keys. <b>No independent verification of this cycle's work has been done.</b> All timings: one shared 1-vCPU AMD EPYC 9655 VM, medians, single runs."),
Paragraph("1. Corrections to cycle 1",H),P("(a) Cycle 1 said liboqs was built OpenSSL off; stateful XMSS/LMS need OpenSSL plus the KEY_SIG_GEN flag, so the label was wrong. The rebuild changed stateful verify times a lot (LMS H5_W4 145.6 to 47.6 us; XMSS-SHA2-H10 888 to 269 us); cycle-1 stateful numbers are superseded (kept in results_cycle1/). (b) The LMS H10_W8 'keygen over 110 s' abort was an artefact: 0.76 s measured. H10_W8 and H15_W4 are now benchmarked. (c) The cycle-1 chart/table order mismatch is fixed: chart and table use one list."),
Paragraph("2. Benchmarks (MEASURED) and libsecp256k1 baseline",H),tbl(d,[60*mm,25*mm,30*mm,30*mm]),
P("ML-DSA-44 verifies in less time than Schnorr (13.3 vs 32.7 us); Falcon-512 is about equal; SLH-DSA-128s is 9x slower. SHRINCS (shrincs-cpp commit 7643d95, one run): stateful verify 0.128 ms, stateless 0.536 ms; the code predates an upstream spec change, so treat as indicative; the Rust crate was not run."),
Paragraph("3. Block weight and DoS (MODEL on measured times)",H),Image("/tmp/wt.png",width=150*mm,height=68*mm),tbl(td,[80*mm,30*mm,30*mm]),Spacer(1,4),tbl(dd,[50*mm,24*mm,24*mm,24*mm,30*mm]),
P("A block of 4M WU filled with ML-DSA-44 spends needs about 12 ms of verification, versus about 212 ms for an all-Schnorr block without batching. Block weight, not CPU, is the binding cost for lattice schemes. LMS with W8 and SLH-DSA-fast are the expensive ones."),
Paragraph("4. Local Bitcoin Core fork prototype (MEASURED)",H),P("Branch of Bitcoin Core v32.1 (kernel library build only; no bitcoind, no libevent here). OP_NOP10 in tapscript is repurposed as OP_CHECKSIGPQ, which concatenates witness chunks and verifies an ML-DSA-44 signature through liboqs. Four synthetic spends through the kernel script verifier with full consensus flags: valid accepted; tampered signature, wrong message, truncated key rejected. Full script verification about 32 us median (3x2000 runs). <b>Limits:</b> the message is a stack item, not the sighash, so this is NOT transaction authorisation; no validation-weight charge; mempool standardness not exercised; stock-Core rejection argued from source, not run."),
Paragraph("5. Relay and consensus rules (read from source)",H),P("Consensus 520 B element limit (interpreter.cpp ~l.1904); policy 80 B tapscript item limit with script and control block exempt (policy.cpp ~l.339); OP_SUCCESSx scan runs before stack-size checks and bypasses the 520 B limit (confirmed from source, per verifier). See docs/RELAY_CONSENSUS_ANALYSIS.md."),
Paragraph("6. Wallet rollback simulation",H),P("Lamport stand-in (not SHRINCS/LMS/XMSS): one reuse of a one-time key reveals about 76% of preimages; grinding cost falls from 2^106 (2 signatures) to 2^49 (3). This shows why restoring state is dangerous, not a number for any real scheme. No HD or hybrid wallet prototype exists yet."),
Paragraph("7. Not done / open",H),P("Rust SHRINCS crate; ARM and hardware-wallet timing; CPU-pinned repeats; XMSS H16/H20 and LMS H20+; sighash-bound opcode; running regtest node with the fork; mempool relay tests; wallet and hybrid prototypes; BIP-360/361 status not re-checked this cycle; liboqs XMSS/LMS +4 B vs RFC wire formats (verifier claim) not re-checked. Tests: 22 pass (4 new).")]
SimpleDocTemplate("/tmp/QBL-004-division-C-cycle2-report.pdf",pagesize=A4,leftMargin=16*mm,rightMargin=16*mm,topMargin=14*mm,bottomMargin=14*mm,title="QBL-004 cycle 2").build(el)
