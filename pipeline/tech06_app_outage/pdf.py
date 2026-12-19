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
circuit(f"{O}/shared_light.png", fg=(20, 30, 50), accent=(200, 110, 0), bg=(255, 255, 255, 255), meter_c=(31, 111, 209), red=(200, 40, 40), green=(20, 140, 70), fill=(248, 249, 252, 255), mode="shared")
bgp(f"{O}/bgp_light.png", fg=(20, 30, 50), accent=(200, 110, 0), blue=(31, 111, 209), green=(20, 140, 70), red=(200, 40, 40), fill=(248, 249, 252, 255), scale=1.5)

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





SRC = [("Meta platforms face disruption reports in India — YourStory, 14 Dec 2026", "https://yourstory.com/2026/12/meta-platforms-face-disruption-reports-in-india"),
       ("WhatsApp, Instagram, Facebook Recovering After Hours-Long Meta Outage In India — Gizbot, 14 Dec 2026", "https://www.gizbot.com/news/whatsapp-instagram-facebook-down-meta-outage-india-live-updates-130325.html"),
       ("Meta platforms WhatsApp, Instagram and Facebook face disruptions across regions including India — Telangana Today, 14 Dec 2026", "https://telanganatoday.com/meta-platforms-whatsapp-instagram-and-facebook-face-disruptions-across-regions-including-india"),
       ("WhatsApp, Instagram and Facebook down: Meta outage disrupts services across India — Open Magazine, 14 Dec 2026", "https://openthemagazine.com/india/whatsapp-instagram-and-facebook-down-meta-outage-disrupts-services-across-india"),
       ("More details about the Oct. 4 Facebook outage — Meta Engineering, 5 Oct 2021", "https://engineering.fb.com/2021/10/05/networking-traffic/outage-details/"),
       ("Understanding How Facebook Disappeared from the Internet — Cloudflare blog, Oct 2021", "https://blog.cloudflare.com/october-2021-facebook-outage"),
       ("Facebook Outage Analysis — ThousandEyes, Oct 2021", "https://www.thousandeyes.com/blog/facebook-outage-analysis")]
link = ParagraphStyle("l", parent=body, fontSize=9, leading=12)

s = [Paragraph("Interesting Tech 06: WhatsApp, Instagram ek saath band kyun? Bade apps down kaise hote hain", h1),
     Paragraph("EasyRGPV  •  Interesting Tech (CSE)  •  Theory notes (Hinglish)", sub),
     Paragraph("Khabar (14 Dec 2026)", h2),
     bl([f"Somvaar 14 Dec 2026, subah ~{T_START} se WhatsApp par messages jaane me dikkat; Instagram aur Facebook par bhi.",
         f"Downdetector India: WhatsApp {WA_REPORTS:,}+ reports, Instagram {IG_REPORTS:,}+ (subah 10–11 baje tak). Kuch ghanton me services normal hui.",
         "Cause: Meta ne (in reports ke time tak) koi wajah nahi batayi. Usi subah Microsoft Azure me bhi incident tha; dono ka link clear nahi.",
         "Isliye neeche jo bataya hai, woh bade apps ke down hone ka <b>general mechanism</b> hai — 14 Dec ka confirmed cause nahi."]),
     KeepTogether([Paragraph("1. Ek message ka safar (request path)", h2), Image(f"{O}/circuit_light.png", width=165 * mm, height=90 * mm)]),
     bl(["<b>DNS:</b> app ka naam (jaise whatsapp.net) IP address me badalta hai — internet ki phone book.",
         "<b>BGP (Border Gateway Protocol):</b> internet ke networks ek doosre ko batate hain ki kaunsa IP kis raaste milega. Route hata (withdraw), to woh IP duniya ke liye 'gayab'.",
         "<b>Load balancer:</b> lakhon requests ko hazaron servers me baant ta hai; kharab server ko list se hata deta hai.",
         "<b>App servers + database:</b> kai data centres me copies; messages, photos, login data store."]),
     KeepTogether([Paragraph("2. Teen apps ek saath kyun girte hain?", h2), Image(f"{O}/shared_light.png", width=165 * mm, height=90 * mm)]),
     Paragraph("Ek company ke apps shared infrastructure par chalte hain: DNS, network backbone, login/identity, storage, aur config/deploy system. Agar koi common layer fail ho (galat config push, network change, software bug), to app ka apna code theek hote hue bhi sab apps ek saath down ho jaate hain. Ise <b>single point of failure</b> kehte hain.", body),
     KeepTogether([Paragraph("3. Case study: 4 Oct 2021 Facebook outage", h2), Image(f"{O}/bgp_light.png", width=140 * mm, height=81 * mm)]),
     Paragraph(f"Meta ke engineering blog ke anusaar, maintenance ke dauraan backbone capacity check karne wali command ne galti se saare backbone links band kar diye; ise rokne wale audit tool me bug tha. DNS servers ne data centres se connection na milne par apne BGP advertisements wapas le liye — DNS servers chal rahe the, par internet unhe dhoondh nahi saka. Remote access bhi down tha, isliye engineers ko data centre jaana pada. Cloudflare aur ThousandEyes ke data ke hisaab se outage lagbhag {H_2021_LO:.0f}–{H_2021_HI:.0f} ghante chala (Cloudflare: 21:28 UTC tak network wapas; ThousandEyes: 22:45 UTC tak zyada tar users ke liye).", body),
     KeepTogether([Paragraph("4. Retry storm aur exponential backoff", h2),
     Paragraph(f"Service fail hone par apps turant retry karte hain. Example: {USERS / 1e7:g} crore phones har 1 s retry karein to 1 minute me {N_FIXED} × 1 crore = <b>{REQ_FIXED / 1e7:g} crore</b> requests. Exponential backoff (1, 2, 4, 8, 16 s wait) me retries {BACKOFF} s par → sirf {N_BACK} requests per phone = <b>{REQ_BACK / 1e7:g} crore</b> ({RATIO:.0f}× kam). Jitter (random wait) se sab phones ek saath nahi aate. Isi wajah se badi services recovery ke time traffic dheere-dheere kholti hain.", body)]),
     KeepTogether([Paragraph("Graphs", h2), Image(f"{O}/graph_light.png", width=170 * mm, height=73.7 * mm),
                   Paragraph("Left: availability vs saal ka downtime (log scale) — har extra '9' se downtime 10 guna kam. Right: ek phone ki total requests — har second retry (seedhi line) vs exponential backoff (lagbhag flat).", body)]),
     Paragraph("Calculation", h2),
     tbl(["Availability", "Downtime / saal"], [["99 %", "87.6 h (3.65 din)"], ["99.9 %", f"{DOWN_999_H:.2f} h"], ["99.99 %", f"{DOWN_9999_MIN:.1f} min"], ["99.999 %", f"{DOWN_99999_MIN:.2f} min"]], [50 * mm, 50 * mm]),
     Spacer(1, 6),
     Paragraph(f"Downtime = (1 − A) × 8760 h.  Saal me ek 3 ghante ka outage → A = (1 − 3/8760) × 100 = <b>{A_3H:.3f} %</b>.", body),
     Paragraph(f"Series (sab zaroori): 5 layers × 99.99 % → 0.9999<super>5</super> = <b>{A_SERIES * 100:.2f} %</b> (system har layer se kamzor).", body),
     Paragraph(f"Parallel (copies): ek server 99 % → 2 copies: 1 − 0.01² = <b>{A_PAR2 * 100:.2f} %</b>, 3 copies: 1 − 0.01³ = <b>{A_PAR3 * 100:.4f} %</b>.", body),
     Paragraph("Myths vs Sach", h2),
     bl(["<b>Myth:</b> outage = hacking. <b>Sach:</b> zyada tar outages galat config/update ya network change se hote hain (2021 wala bhi).",
         "<b>Myth:</b> app reinstall karo. <b>Sach:</b> dikkat server side hai; reinstall se kuch nahi hota (bina backup ke reinstall se purani chats khone ka risk).",
         "<b>Myth:</b> messages gayab. <b>Sach:</b> bheje gaye messages phone par queue me (clock icon) rehte hain aur service lautne par jaate hain.",
         "<b>Myth:</b> badi company kabhi down nahi hoti. <b>Sach:</b> 100 % uptime possible nahi; companies '9s' badhaati hain."]),
     Paragraph("Aapke liye", h2),
     bl(["Outage me Downdetector ya official status page dekho; 'WhatsApp theek karo' wale links / APK se bacho — aise time scams badhte hain.",
         "DNS, BGP, routing, load balancing, caching — Computer Networks syllabus ke topics hain; yeh outage unka real example hai.",
         "Careers: Site Reliability Engineer (SRE), DevOps, cloud/network engineer — canary deploy, rollback, monitoring, backoff.",
         "Mini project: apni website ka uptime monitor banao aur API calls me exponential backoff + jitter likho."]),
     KeepTogether([Paragraph("Viva / Quiz", h2),
     nl(["<b>DNS kya karta hai?</b> — Domain name ko IP address me resolve karta hai.",
         "<b>BGP kya hai?</b> — Internet ke autonomous systems ke beech routing protocol; batata hai kaunsa IP prefix kis raaste milega.",
         "<b>BGP route withdraw hone ka asar?</b> — Us prefix tak koi raasta nahi; servers chal rahe hon tab bhi unreachable.",
         "<b>Load balancer ka kaam?</b> — Requests ko kai servers me baantna aur unhealthy server ko hatana.",
         f"<b>99.99 % availability = saal me kitna downtime?</b> — ~{DOWN_9999_MIN:.0f} minute.",
         "<b>Single point of failure?</b> — Aisa component jiske fail hone se poora system ruk jaaye.",
         "<b>Exponential backoff?</b> — Har failed retry ke baad wait double karna (1, 2, 4, 8 s...), plus jitter.",
         "<b>Series vs parallel availability?</b> — Series: product (A1·A2·...); parallel: 1 − (1−A)<super>n</super>."])]),
     Paragraph("Sources", h2)] + [Paragraph(f'{t}<br/><font color="#1F6FD1">{u}</font>', link) for t, u in SRC] + [
     Paragraph("Note: yeh notes 20 Dec 2026 tak ki reports par hain. Meta ne 14 Dec 2026 outage ka cause publicly nahi bataya tha; video aur notes me dikhaya mechanism general hai. Downdetector numbers user reports hain, users ki asli ginti nahi.", sub)]

SimpleDocTemplate(f"{O}/Tech06_App_Outage_Theory.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                  title="Interesting Tech 06 - Why big apps go down together").build(s)
print("ok")
