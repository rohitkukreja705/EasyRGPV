from common import *
from reportlab.lib.pagesizes import A4
from reportlab.platypus import KeepTogether, SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, ListFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

pdfmetrics.registerFont(TTFont("DV", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
import os
O = os.environ.get("OUT", "/home/claude/yt/out"); os.makedirs(O, exist_ok=True)
for md in ("dense", "full"):
    circuit(f"{O}/moe_{md}_light.png", fg=(20, 30, 50), accent=(200, 70, 10), bg=(255, 255, 255, 255), meter=(31, 111, 209), mode=md)
graph(f"{O}/graph_light.png", dark=False)

ss = getSampleStyleSheet()
body = ParagraphStyle("b", parent=ss["BodyText"], fontName="DV", fontSize=10.5, leading=15)
h1 = ParagraphStyle("h1", parent=body, fontName="DVB", fontSize=18, leading=23, spaceAfter=4)
h2 = ParagraphStyle("h2", parent=body, fontName="DVB", fontSize=13, leading=18, spaceBefore=10, spaceAfter=4, textColor=colors.HexColor("#C2410C"))
sub = ParagraphStyle("s", parent=body, textColor=colors.HexColor("#555555"))

def bl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="bullet", leftIndent=14)
def nl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="1", leftIndent=16)

def tbl(head, rows, cw):
    t = Table([head] + rows, colWidths=cw)
    t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "DV"), ("FONTNAME", (0, 0), (-1, 0), "DVB"), ("FONTNAME", (-1, 1), (-1, -1), "DVB"),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#FDE8D7")), ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                           ("ALIGN", (0, 0), (-1, -1), "CENTER"), ("FONTSIZE", (0, 0), (-1, -1), 9)]))
    return t

SRC = [("Mistral docs — Release note: Mistral 5 Nano and Flash public preview (17 Dec 2026)", "https://docs.mistral.ai/resources/release-notes/2026-12-17-mistral-5-nano-and-flash-public-preview"),
       ("Mistral docs — Mistral 5 Flash model card", "https://docs.mistral.ai/models/mistral-5-flash"),
       ("DataCamp — Mistral 5 Nano and Flash (18 Dec 2026)", "https://www.datacamp.com/blog/mistral-5-nano-and-flash"),
       ("InfoWorld — Mistral 5 open-weight models put a $1B revenue gate on enterprise use (18 Dec 2026)", "https://www.infoworld.com/article/4263203/mistral-5-open-weight-models-put-a-1b-revenue-gate-on-enterprise-use.html"),
       ("Analytics India Magazine — Mistral 5 is Europe's answer to DeepSeek, Qwen and Kimi (18 Dec 2026)", "https://analyticsindiamag.com/ai-news/mistral-5-is-europes-answer-to-deepseek-qwen-and-kimi"),
       ("Background: Shazeer et al., Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer (2017); Jiang et al., Mixtral of Experts (2024)", "https://arxiv.org/abs/2401.04088")]
L = ", ".join
s = [Paragraph("Interesting Tech 09: Mistral 5 — How Can a 422B AI Model Use Only 24B per Word? (Mixture of Experts)", h1),
     Paragraph("EasyRGPV  •  Interesting Tech: Electronics, IT &amp; CSE  •  Theory notes", sub),
     Paragraph("The news (17 Dec 2026)", h2),
     Paragraph("On 17 December 2026, Mistral AI released public previews of two open-weight language models, <b>Mistral 5 Flash</b> and <b>Mistral 5 Nano</b>. Both are <b>Mixture-of-Experts (MoE)</b> models, pretrained jointly with NVIDIA (Nemotron Coalition) and post-trained by Mistral. They accept text and images and have a 1 million-token context window with up to 256K output tokens.", body),
     tbl(["Model", "Total parameters", "Active per token", "Share used", "Hardware (per sources)"],
         [["Mistral 5 Flash", "422.1 B", "24.1 B", f"{FRAC_FLASH * 100:.1f} %", "8 × H100 or 4 × H200"],
          ["Mistral 5 Nano", "95 B", "6.7 B", f"{FRAC_NANO * 100:.1f} %", "single Hopper GPU"]],
         [32 * mm, 30 * mm, 30 * mm, 22 * mm, 46 * mm]),
     Paragraph("How a dense transformer layer works", h2),
     Paragraph("A transformer is a stack of layers. Each layer has an <b>attention</b> block (tokens look at each other) and a <b>feed-forward network (FFN)</b> applied to each token separately. In a <b>dense</b> model every FFN weight is used for every token. A forward pass costs about <b>2 operations (one multiply + one add) per parameter used, per token</b>.", body),
     KeepTogether([Image(f"{O}/moe_dense_light.png", width=150 * mm, height=76.4 * mm)]),
     Paragraph("How a Mixture-of-Experts layer works", h2),
     bl(["The single large FFN is replaced by <b>N smaller FFNs called experts</b>.",
         "A small <b>router</b> (gating network, a linear layer) computes a score (logit) for every expert from the token's vector; softmax turns the scores into probabilities.",
         "Only the <b>top-k</b> experts run (k = 2 in the example). Their probabilities are renormalised so they add to 1, and the layer output is the <b>weighted sum</b> of those experts' outputs.",
         "Routing is done <b>for every token in every layer</b>, so neighbouring words can go to different experts.",
         "During training an extra <b>load-balancing (auxiliary) loss</b> stops the router from sending most tokens to a few experts.",
         "Key idea: <b>compute follows the active parameters, memory follows the total parameters</b>."]),
     KeepTogether([Image(f"{O}/moe_full_light.png", width=150 * mm, height=76.4 * mm),
                   Paragraph("MoE layer with 8 experts and top-2 routing (worked example below).", sub)]),
     Paragraph("Worked example: router for one token", h2),
     Paragraph("Router logits for 8 experts: " + L(f"{v:+.1f}" for v in LOGITS) + ". Softmax p<sub>i</sub> = e<super>z<sub>i</sub></super> / Σ e<super>z<sub>j</sub></super> gives " + L(f"E{i + 1} = {p:.3f}" for i, p in enumerate(P_ALL)) + ".", body),
     Paragraph(f"Top-2 = Expert 3 ({P_ALL[2]:.3f}) and Expert 6 ({P_ALL[5]:.3f}). Renormalised weights: w<sub>3</sub> = e<super>2.3</super> / (e<super>2.3</super> + e<super>1.6</super>) = <b>{W_TOP[0]:.3f}</b>, w<sub>6</sub> = <b>{W_TOP[1]:.3f}</b>. Output y = {W_TOP[0]:.2f}·E3(x) + {W_TOP[1]:.2f}·E6(x). The other 6 experts are not computed for this token.", body),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph("Left: total vs active parameters of Mistral 5 Flash and Nano. Right: router probabilities for the example token; the top two (green) are used.", body)]),
     Paragraph("Calculations", h2),
     Paragraph(f"Share of weights used per token: Flash 24.1 / 422.1 = <b>{FRAC_FLASH * 100:.1f} %</b>; Nano 6.7 / 95 = <b>{FRAC_NANO * 100:.1f} %</b>.", body),
     Paragraph(f"Compute per token: a dense 422.1B model ≈ 2 × 422.1 × 10<super>9</super> = <b>{FLOP_DENSE / 1e9:.0f} billion</b> operations; Flash ≈ 2 × 24.1 × 10<super>9</super> = <b>{FLOP_FLASH / 1e9:.0f} billion</b> → about <b>{SPEEDUP:.1f}×</b> less work per token (attention cost ignored).", body),
     Paragraph(f"Memory for weights (all experts must be loaded): bytes = parameters × bits / 8. Flash: 16-bit → <b>{MEM[16]:.0f} GB</b>, 8-bit → <b>{MEM[8]:.0f} GB</b>, 4-bit → <b>{MEM[4]:.0f} GB</b>. Eight H100 GPUs (80 GB each) give {GPU_MEM} GB, which is why Flash needs a multi-GPU server.", body),
     Paragraph(f"API price per million tokens (Mistral docs): Flash $0.21 input, $0.025 cached input, $0.60 output; Nano exactly half ($0.105 / $0.0125 / $0.30). Cached input is 0.21 / 0.025 ≈ <b>{CACHE_RATIO:.1f}×</b> cheaper.", body),
     Paragraph("Myths vs Facts", h2),
     bl(["<b>Myth:</b> a 422B model does 422B of work for every word. <b>Fact:</b> only 24.1B parameters are active per token.",
         "<b>Myth:</b> each expert is a subject expert (maths, Hindi …). <b>Fact:</b> experts are learned FFN blocks chosen per token; the routing analysis in the Mixtral paper found no clear topic-wise specialisation.",
         "<b>Myth:</b> open weights means open source with no rules. <b>Fact:</b> the Mistral licence is a modified MIT licence; organisations with annual revenue above $1 billion, and model-as-a-service businesses, need a separate agreement."]),
     Paragraph("What it means for students", h2),
     bl(["MoE is now common in large models, so 'parameters' alone does not tell you the cost: always ask for <b>total</b> (memory) and <b>active</b> (compute).",
         "APIs charge per token; caching repeated input (like a long system prompt) cuts cost.",
         "Smaller open MoE models such as Nano can be self-hosted on one data-centre GPU."]),
     KeepTogether([Paragraph("Quick quiz", h2),
     Paragraph(f"A model has 64 experts per layer and uses top-2 routing. What fraction of the expert weights runs per token? <b>Answer:</b> 2 / 64 = {QUIZ * 100:.1f} %.", body)]),
     KeepTogether([Paragraph("Viva / interview questions", h2),
     nl(["<b>What is a Mixture-of-Experts model?</b> — A model whose FFN layers are split into many experts, with a router choosing a few experts for each token.",
         "<b>What does the router do?</b> — Scores all experts for a token (softmax), selects the top-k and weights their outputs.",
         "<b>Total vs active parameters?</b> — Total = all weights stored (memory); active = weights used per token (compute).",
         "<b>Why does an MoE model still need lots of GPU memory?</b> — Every expert may be needed by some token, so all must be loaded.",
         "<b>Why is a load-balancing loss used?</b> — To spread tokens across experts so that all experts are used and trained.",
         "<b>Approximate compute per token of a forward pass?</b> — About 2 × (active parameters) operations."])]),
     Paragraph("Sources", h2),
     bl([f"{t}: <font color='#1F6FD1'>{u}</font>" for t, u in SRC])]

SimpleDocTemplate(f"{O}/Tech09_MoE_Mistral5_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Interesting Tech 09 - Mixture of Experts (Mistral 5)").build(s)
print("ok")
