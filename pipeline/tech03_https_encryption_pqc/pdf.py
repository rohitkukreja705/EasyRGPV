from common import (circuit, graph, NSA_DATE, CERTIN_DATE, CERTIN_ID, LABS_DATE, CHROME_DATE, LAB_MIGRATE, P, G, A_SEC, B_SEC, A_PUB, B_PUB, S_ALICE, S_BOB, BF, BF56_HOURS, UNIVERSE_AGE, X25519_SHARE, MLKEM768_EK, MLKEM768_CT, HYB_CLIENT, HYB_SERVER, HYB_SECRET)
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
circuit(f"{O}/circuit_light.png", fg=(20, 30, 50), accent=(200, 110, 0), bg=(255, 255, 255, 255), meter_c=(31, 111, 209), red=(200, 40, 40), green=(110, 200, 140), fill=(248, 249, 252, 255))
graph(f"{O}/graph_light.png", dark=False)

ss = getSampleStyleSheet()
body = ParagraphStyle("b", parent=ss["BodyText"], fontName="DV", fontSize=10.5, leading=15)
h1 = ParagraphStyle("h1", parent=body, fontName="DVB", fontSize=18, leading=23, spaceAfter=4)
h2 = ParagraphStyle("h2", parent=body, fontName="DVB", fontSize=13, leading=18, spaceBefore=10, spaceAfter=4, textColor=colors.HexColor("#C2410C"))
cell = ParagraphStyle("c", parent=body, fontSize=8.5, leading=11)
sub = ParagraphStyle("s", parent=body, textColor=colors.HexColor("#555555"))

def bl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="bullet", leftIndent=14)
def nl(items): return ListFlowable([Paragraph(t, body) for t in items], bulletType="1", leftIndent=16)

def tbl(head, rows, cw):
    t = Table([head] + rows, colWidths=cw)
    t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "DV"), ("FONTNAME", (0, 0), (-1, 0), "DVB"), ("FONTNAME", (-1, 1), (-1, -1), "DVB"),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#FDE8D7")), ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                           ("ALIGN", (0, 0), (-1, -1), "CENTER"), ("FONTSIZE", (0, 0), (-1, -1), 9)]))
    return t





SRC = [("OpenAI and Anthropic Confirm Internet Cryptography Weaknesses Found During AI Model Testing — The Hacker News, 5 Dec 2026", "https://thehackernews.com/2026/12/openai-and-anthropic-confirm.html"),
       ("AI models found flaws in internet cryptography, OpenAI and Anthropic confirmed — Help Net Security, 7 Dec 2026 (updated 9 Dec)", "https://www.helpnetsecurity.com/2026/12/07/openai-anthropic-ai-models-cryptography-flaws/"),
       ("Anthropic, OpenAI confirm flaws in cryptography securing the internet — BleepingComputer, Dec 2026", "https://www.bleepingcomputer.com/news/security/anthropic-openai-confirm-flaws-in-cryptography-securing-the-internet/"),
       ("CERT-In asks organisations to start moving to quantum-safe encryption — Communications Today, 7 Dec 2026", "https://www.communicationstoday.co.in/cert-in-asks-organisations-to-start-moving-to-quantum-safe-encryption/"),
       ("Are Indian companies ready for quantum threats? CERT-In issues critical warning — DQ India, 7 Dec 2026", "https://www.dqindia.com/cybersecurity/cert-in-ai-quantum-cryptography-warning-india-12873902"),
       ("RFC 10024: Post-Quantum Traditional (PQ/T) Hybrid Key Agreement Mechanisms for TLS 1.3 — IETF, Aug 2026", "https://www.rfc-editor.org/rfc/rfc10024.html")]
link = ParagraphStyle("l", parent=body, fontSize=9, leading=12)

s = [Paragraph("Interesting Tech 03: HTTPS ka lock khatre me? AI, cryptography ki kamzori aur post-quantum crypto", h1),
     Paragraph("EasyRGPV  •  Trending Tech (CSE)  •  Theory notes (Hinglish)  •  Facts as of 17 Dec 2026", sub),
     Paragraph("Khabar (news peg)", h2),
     bl([f"<b>{NSA_DATE}:</b> US NSA ne National Security Systems ke owners ko post-quantum cryptography (PQC) par transition 'immediately accelerate' karne ko kaha.",
         f"<b>{CERTIN_DATE}:</b> CERT-In ne Critical advisory <b>{CERTIN_ID}</b> jaari ki: RSA, Diffie-Hellman aur elliptic-curve (ECC) use karne wale systems ki inventory banao, 'harvest now, decrypt later' risk dekho, time-bound PQC migration plan banao; TLS 1.3 aur hybrid group X25519MLKEM768 enable karo.",
         f"<b>{LABS_DATE}:</b> OpenAI aur Anthropic ne confirm kiya ki unreleased AI models ki testing ke dauraan kuch widely used cryptography ke 'underlying mathematics' me kamzori mili, jo 'hamesha se thi'. Algorithms ke naam, methods aur timeline public nahi kiye. Unke mutabik public ke liye turant khatra nahi hai aur NIST ke post-quantum standards par asar nahi. Dono ne apna PQC migration '{LAB_MIGRATE}' tak la diya.",
         "US agencies (NSA, CISA, ONCD) ke joint statement ke mutabik yeh advances 'immediate and widespread threat' nahi hain.",
         f"<b>Google Chrome:</b> {CHROME_DATE} se ECDSA P-256 use karne wali certificate authority (CA) keys par trust band; aisi chain wali sites par full-page warning."]),
     Paragraph("Theory 1: Encryption ke do hisse", h2),
     bl(["<b>Symmetric cipher (AES-256-GCM):</b> dono taraf ek hi secret key; bahut fast; HTTPS me saara data isi se lock hota hai.",
         "<b>Public-key cryptography:</b> (a) <b>key exchange</b> — anjaan server ke saath, sabke saamne, ek common secret banana (Diffie-Hellman, ECDH / X25519, P-256); (b) <b>digital signature</b> — server ki pehchaan prove karna (RSA, ECDSA). Certificate par CA ka signature hota hai; browser kuch root CAs par trust karta hai.",
         "Public-key ki security 'one-way' math problems par tiki hai: aage calculate karna aasaan, ulta nikaalna bahut mushkil (factoring, discrete log, elliptic-curve discrete log). Is khabar ki kamzori isi hisse ke maths ki hai."]),
     Paragraph("Theory 2: Diffie-Hellman — chhote numbers ka example", h2),
     tbl(["Step", "Browser", "Server", "Public (sab dekh sakte)"],
         [["Agree", "—", "—", f"p = {P}, g = {G}"],
          ["Secret chuno", f"a = {A_SEC}", f"b = {B_SEC}", "—"],
          ["Bhejo", f"A = {G}^{A_SEC} mod {P} = {A_PUB}", f"B = {G}^{B_SEC} mod {P} = {B_PUB}", f"A = {A_PUB}, B = {B_PUB}"],
          ["Common secret", f"{B_PUB}^{A_SEC} mod {P} = {S_ALICE}", f"{A_PUB}^{B_SEC} mod {P} = {S_BOB}", "chor ko nahi pata"]],
         [28 * mm, 45 * mm, 45 * mm, 52 * mm]),
     Paragraph(f"Chor ke paas p, g, A, B hain; a ya b nikaalna 'discrete log' problem hai. Asli internet me ~256-bit numbers (X25519 / P-256) use hote hain, isliye 'har value try karo' wala raasta practically namumkin.", body),
     KeepTogether([Paragraph("Diagram: TLS 1.3 handshake (hybrid post-quantum)", h2), Image(f"{O}/circuit_light.png", width=165 * mm, height=90 * mm),
                   Paragraph(f"1–2: key share me purana X25519 ({X25519_SHARE} B) aur naya ML-KEM-768 dono: client {HYB_CLIENT} B, server {HYB_SERVER} B. 3: certificate + signature (Chrome ka P-256 CA badlaav yahan). 4: dono secrets mila ke {HYB_SECRET}-byte shared secret se session key. 5: data AES-256-GCM se encrypted.", body)]),
     Paragraph("Theory 3: 'Maths me kamzori' ka matlab", h2),
     bl(["Software bug ek program ki galti hoti hai (patch se theek). Maths ki kamzori ka matlab: problem ko ulta solve karne ka koi tez shortcut — har implementation par asar.",
         "<b>Harvest now, decrypt later:</b> attacker aaj encrypted traffic record kar le aur baad me tod sake — isliye lambe samay tak secret rehne wale data ke liye abhi se migration.",
         "Companies ne yeh nahi bataya ki attack ke liye quantum computer chahiye ya nahi."]),
     Paragraph("Theory 4: Post-quantum cryptography (PQC)", h2),
     bl(["<b>ML-KEM</b> (NIST FIPS 203) — lattice-based key encapsulation: 'noise mila ke likhe linear equations' (learning with errors) solve karna quantum computer ke liye bhi mushkil maana jaata hai. <b>ML-DSA</b> — lattice-based signature.",
         "<b>Hybrid X25519MLKEM768</b> (RFC 10024): ek hi handshake me classical X25519 aur ML-KEM-768 dono; attacker ko dono todne padenge. Shared secret = 32 B + 32 B.",
         "PQC keys badi hoti hain (ML-KEM-768 encapsulation key 1184 B vs X25519 32 B) — par poore handshake me sirf ~1 KB extra."]),
     KeepTogether([Paragraph("Graph", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph("Left: 10¹² guesses/second par poori key space try karne ka samay (log scale). Right: TLS key share sizes (bytes).", body)]),
     Paragraph("Calculation", h2),
     Paragraph(f"56-bit: 2⁵⁶ / 10¹² = {2 ** 56 / 1e12:,.0f} s ≈ <b>{BF56_HOURS:.0f} ghante</b>", body),
     Paragraph(f"128-bit: 2¹²⁸ / 10¹² / (3.156×10⁷ s/saal) ≈ <b>{BF[128] / 1e19:.2f} × 10¹⁹ saal</b>  →  universe ki umar (1.38 × 10¹⁰ saal) se ~{BF[128] / UNIVERSE_AGE / 1e7:.0f} crore guna", body),
     Paragraph(f"256-bit: ≈ {BF[256] / 1e57:.1f} × 10⁵⁷ saal", body),
     Paragraph(f"Hybrid client share = {MLKEM768_EK} + {X25519_SHARE} = <b>{HYB_CLIENT} B</b>;  server = {MLKEM768_CT} + {X25519_SHARE} = <b>{HYB_SERVER} B</b>;  {HYB_CLIENT} / {X25519_SHARE} = {HYB_CLIENT // X25519_SHARE}×", body),
     Paragraph("Conclusion: brute force se modern keys nahi toot-ti; khatra sirf maths ke shortcut se hai — wahi is khabar ka point hai.", body),
     Paragraph("Myths vs Sach", h2),
     bl(["<b>Myth:</b> HTTPS toot gaya, online banking band karo. <b>Sach:</b> labs aur US agencies ke mutabik public ke liye turant khatra nahi.",
         "<b>Myth:</b> quantum computer ne tod diya. <b>Sach:</b> companies ne nahi bataya ki quantum computer chahiye.",
         "<b>Myth:</b> AES bhi gaya. <b>Sach:</b> khabar public-key hisse (key exchange / signature) ki hai; CERT-In ki list bhi RSA, DH, ECC hai.",
         "<b>Myth:</b> hume kuch nahi karna. <b>Sach:</b> browser / OS updates ON rakho — naye algorithms updates se hi aate hain."]),
     Paragraph("Aapke liye (defensive steps)", h2),
     bl(["User: Chrome / Android / Windows auto-update ON; full-page certificate warning aaye to site par aage mat badho.",
         "Web developer / admin: TLS 1.3, hybrid X25519MLKEM768 jahan supported; certificate chain me ECDSA P-256 CA check karo (P-384 interim); ACME se automatic renewal.",
         "Student / career: RSA, DH, ECC, lattice crypto basics; 'crypto inventory' aur PQC migration banks, telecom aur government me nayi demand."]),
     KeepTogether([Paragraph("Viva / Quiz", h2),
     nl(["<b>HTTPS me data kaun encrypt karta hai?</b> — Symmetric cipher (AES-GCM).",
         "<b>Key exchange ka kaam?</b> — Public channel par common secret key banana.",
         f"<b>p = {P}, g = {G}, a = {A_SEC} → A?</b> — {G}^{A_SEC} mod {P} = {A_PUB}.",
         "<b>Hybrid key exchange kyun?</b> — Classical + PQC dono; ek toota to bhi doosra bachata hai.",
         "<b>Harvest now, decrypt later kya hai?</b> — Aaj data record, baad me decrypt.",
         f"<b>Chrome P-256 CA keys par trust kab band karega?</b> — {CHROME_DATE}."])]),
     Paragraph("Sources", h2)] + [Paragraph(f'{t}<br/><link href="{u}" color="blue">{u}</link>', link) for t, u in SRC]

SimpleDocTemplate(f"{O}/Tech03_HTTPS_Encryption_PQC_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Interesting Tech 03 - HTTPS, AI and Post-Quantum Cryptography").build(s)
print("ok")
