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
circuit(f"{O}/circuit_light.png", fg=(20, 30, 50), accent=(200, 110, 0), bg=(255, 255, 255, 255), meter_c=(31, 111, 209), red=(200, 40, 40), green=(20, 140, 70), fill=(248, 249, 252, 255))
graph(f"{O}/graph_light.png", dark=False)
circuit(f"{O}/otp_light.png", fg=(20, 30, 50), accent=(200, 110, 0), bg=(255, 255, 255, 255), meter_c=(31, 111, 209), red=(200, 40, 40), green=(20, 140, 70), fill=(248, 249, 252, 255), mode="otp")
auth(f"{O}/auth_light.png", fg=(20, 30, 50), accent=(200, 110, 0), blue=(31, 111, 209), green=(20, 140, 70), red=(200, 40, 40), fill=(248, 249, 252, 255), scale=1.5)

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





SRC = [("Enforce SIM Binding For New Accounts By Jan 1: Govt To Messaging Apps — Inc42, 12 Dec 2026", "https://inc42.com/buzz/enforce-sim-binding-for-new-accounts-by-jan-1-govt-to-messaging-apps/"),
       ("DoT: SIM binding mandatory for messaging apps from Jan 1, 2027; web and desktop access unaffected — FoneArena, 12 Dec 2026", "https://www.fonearena.com/blog/498671/dot-sim-binding-mandate-messaging-apps.html"),
       ("2027 SIM-binding transition: web chats spared as govt details phased rollout — Business Today, 13 Dec 2026", "https://www.businesstoday.in/technology/story/2027-sim-binding-transition-web-chats-spared-as-govt-details-phased-rollout-from-january-1-572948-2026-12-13"),
       ("DoT makes SIM binding need-based, drops mandatory implementation clause — YourStory, 11 Dec 2026", "https://yourstory.com/2026/12/dot-makes-sim-binding-need-based-drops-mandatory-implementation-clause"),
       ("DoT extends SIM-binding deadline for messaging apps to Dec 31 — Outlook Business (PTI), 2 Apr 2026", "https://www.outlookbusiness.com/economy-and-policy/dot-extends-sim-binding-deadline-for-messaging-apps-to-dec-31"),
       ("India set to enforce SIM binding for messaging apps from 2027 to curb cyber fraud — Deccan Herald, 23 Oct 2026", "https://www.deccanherald.com/india/india-set-to-enforce-sim-binding-for-messaging-apps-from-2027-to-curb-cyber-fraud-4191850"),
       ("The critical role of your SIM card in UPI verification — Paytm blog", "https://paytm.com/blog/payments/upi/critical-role-sim-card-upi-verification/"),
       ("Device binding in Android fintech apps — Comviva blog", "https://www.comviva.com/blog/device-binding-in-android-fintech-apps-your-phone-is-the-key-to-your-bank-account/")]
link = ParagraphStyle("l", parent=body, fontSize=9, leading=12)

s = [Paragraph("Interesting Tech 05: SIM binding — 1 Jan 2027 se WhatsApp/Telegram ke liye SIM phone me kyun zaroori?", h1),
     Paragraph("EasyRGPV  •  Interesting Tech (IT)  •  Theory notes (Hinglish)  •  facts as of 19 Dec 2026", sub),
     Paragraph("Khabar (news peg)", h2),
     bl(["<b>12 Dec 2026:</b> Ministry of Communications (DoT) ne bataya ki <b>1 Jan 2027</b> se messaging app providers (WhatsApp, Telegram, Signal jaise) naye user accounts <b>sirf SIM binding ke saath</b> banayenge.",
         "<b>Purane accounts</b> (31 Dec 2026 tak active): app automatic, background me check karega ki registered number ka SIM device me hai — 'graded, non-intrusive' transition.",
         "Check fail (dual SIM, SIM nahi, doosra SIM): in-app notice aur online help → phir phased restrictions → adequate mauke ke baad logout. Niyam poora karne par dobara login ho sakta hai.",
         "<b>Web / desktop:</b> chalta rahega — laptop me SIM nahi chahiye; bas SIM-bound phone se link karna hai.",
         "<b>History:</b> DoT ne 28 Nov 2025 ko Telecom Cyber Security rules ke tahat directions di thi (90 din ka window, 26 Feb 2026). Deadline baad me 31 Dec 2026 tak badhi.",
         f"<b>Wajah:</b> fraudster kisi number se account bana kar bina SIM ke app chalate hain → trace karna mushkil (digital arrest, impersonation scams). 2025 me India me cyber fraud se ₹{FRAUD_CR:,} crore se zyada ka nuksaan (MHA data, news reports)."]),
     Paragraph("1. OTP registration: sirf ek baar ka check", h2),
     Paragraph("Aaj tak: app number leta hai, server OTP SMS bhejta hai, user OTP daalta hai, account ON. OTP sirf yeh saabit karta hai ki <i>us ek pal</i> SMS us SIM wale phone tak pahuncha. Baad me SIM nikaal do ya badal do, app phir bhi chalta rehta hai. Agar fraudster kisi bahane OTP maang le, to woh apne phone par aapke number se account chala sakta hai.", body),
     KeepTogether([Image(f"{O}/otp_light.png", width=165 * mm, height=90 * mm)]),
     Paragraph("2. SIM ke andar kya hai?", h2),
     bl([f"<b>ICCID</b> ({ICCID_DIGITS[0]}–{ICCID_DIGITS[1]} digit): SIM card ka serial number (card par chhapa).",
         f"<b>IMSI</b> ({IMSI_DIGITS} digit max): network me subscriber ki pehchaan = MCC (country, India {MCC_INDIA[0]}/{MCC_INDIA[1]}) + MNC (operator) + MSIN.",
         f"<b>Ki</b> ({KI_BITS} bit secret key): SIM chip ke andar band; operator ke Authentication Centre (AuC) ke paas iski copy.",
         f"<b>Challenge-response:</b> network ek {RAND_BITS}-bit random number RAND bhejta hai; SIM Ki se RES banata hai; operator apni copy se XRES banakar milata hai. Ki kabhi bahar nahi jaati, isliye SIM ki copy banana bahut mushkil hai."]),
     KeepTogether([Image(f"{O}/auth_light.png", width=125 * mm, height=72.4 * mm)]),
     Paragraph("3. SIM binding check kaise hota hai (common tareeka)", h2),
     Paragraph("Har app ka exact tareeka uska apna hai, par UPI apps saalon se yeh idea use kar rahe hain:", body),
     nl(["App aapke phone ke SIM se ek SMS verification server ko bhejta hai.",
         "Server dekhta hai: SMS ka sender number = registered number? Match → SIM isi phone me hai. Mismatch ya SIM inactive → verification fail.",
         "App ek private/public key pair banata hai; private key phone ke hardware-backed Keystore me rehti hai (bahar nahi nikal sakti) — account us device se 'bandh' jaata hai.",
         "App samay samay par check karta hai ki wahi SIM abhi bhi phone me hai; SIM nikla/badla → notice → restriction → logout."]),
     KeepTogether([Image(f"{O}/circuit_light.png", width=165 * mm, height=90 * mm)]),
     KeepTogether([Paragraph("Timeline aur numbers", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm)]),
     Paragraph("Calculation", h2),
     tbl(["Cheez", "Calculation", "Result"],
         [["6-digit OTP options", "10⁶", "10 lakh"],
          [f"{OTP_TRIES} try me guess ka chance", f"{OTP_TRIES} / 10⁶", f"{P_GUESS * 100:.4f} %"],
          ["SIM key Ki options", "2¹²⁸", "≈ 3.4 × 10³⁸"],
          ["Zeros ki ginti (log₁₀)", "128 × log₁₀2", f"{LOG_KI:.1f}"],
          ["Pehli deadline", "28 Nov 2025 → 26 Feb 2026", f"{(D_OLD_DEADLINE - D_RULES).days} din"],
          ["Naye niyam tak", "19 Dec 2026 → 1 Jan 2027", f"{DAYS_LEFT} din"]],
         [55 * mm, 60 * mm, 45 * mm]),
     Paragraph("Matlab: OTP guess karna lagbhag namumkin hai — fraud OTP <i>maang kar</i> hota hai. Isliye check 'OTP kisne daala' se badal kar 'SIM kis phone me hai' par aa raha hai.", body),
     KeepTogether([Paragraph("Myths vs Sach", h2),
     bl(["<b>Myth:</b> 1 Jan ko sabka WhatsApp band. <b>Sach:</b> purane accounts ke liye graded check — notice, help, phir restriction.",
         "<b>Myth:</b> WhatsApp Web ke liye laptop me SIM chahiye. <b>Sach:</b> nahi, SIM-bound phone se link kaafi.",
         "<b>Myth:</b> SIM binding se app message padhega. <b>Sach:</b> yeh sirf SIM aur number ka check hai, chat content ka nahi.",
         "<b>Myth:</b> ab fraud khatam. <b>Sach:</b> OTP/PIN maangne wale calls ab bhi aayenge — kabhi share mat karo."])]),
     Paragraph("Aapke liye (safety)", h2),
     bl(["Jis number se messaging app hai, woh SIM phone me active rakho; dual SIM me sahi slot chuno.",
         "Naya phone / SIM change: pehle SIM lagao, phir app verification.",
         "OTP, UPI PIN kisi ko mat do — bank, police ya company kabhi nahi maangti.",
         "Achanak 'No service' → SIM swap ho sakta hai; turant operator ko call karo.",
         "Sanchar Saathi portal (sancharsaathi.gov.in) par dekho aapke naam par kitne mobile connections hain. Fraud → 1930 helpline ya cybercrime.gov.in."]),
     KeepTogether([Paragraph("Viva / Quiz", h2),
     nl(["<b>OTP kya saabit karta hai?</b> — Us pal SMS registered SIM wale phone tak pahuncha (one-time check).",
         f"<b>SIM ki secret key?</b> — Ki, {KI_BITS} bit; SIM se bahar nahi aati.",
         "<b>Challenge-response kya hai?</b> — Network RAND bhejta hai, SIM Ki se RES banata hai, operator XRES se milata hai.",
         "<b>ICCID vs IMSI?</b> — ICCID = card ka serial; IMSI = network me subscriber identity (MCC+MNC+MSIN).",
         "<b>UPI-style SIM check?</b> — Phone ke SIM se SMS; server sender number ko registered number se milata hai.",
         "<b>1 Jan 2027 se kya badla?</b> — Naye messaging accounts sirf SIM binding se; purane ka automatic graded check.",
         "<b>Device binding me key kahan rehti hai?</b> — Phone ke hardware-backed Keystore me; sirf public key server ko."])]),
     Paragraph("Sources", h2)] + [Paragraph(f'{t}<br/><font color="#1F6FD1">{u}</font>', link) for t, u in SRC] + [
     Paragraph("Note: yeh notes 19 Dec 2026 tak ki reports par hain. Apps ka exact verification tareeka unka apna hai; upar 'common tareeka' UPI apps ke documented flow par based hai.", sub)]

SimpleDocTemplate(f"{O}/Tech05_SIM_Binding_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Interesting Tech 05 - SIM binding for messaging apps").build(s)
print("ok")
