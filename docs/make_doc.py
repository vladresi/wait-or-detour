"""Build the Word report in Romanian or English. Numbers are read from results/.
uv run --with python-docx python docs/make_doc.py ro|en
"""
import csv
import io
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
BLUE = RGBColor(0x1F, 0x4E, 0x8C)
AUTHOR = "Resiga Mircea Vlad"
EN = sys.argv[1:] == ["en"]
if not EN and sys.argv[1:] != ["ro"]:
    sys.exit("usage: make_doc.py ro|en")


def num(x, n=0):
    return f"{x:.{n}f}" if EN else f"{x:.{n}f}".replace(".", ",")


# ---- data
def read(name):
    return list(csv.DictReader(open(ROOT / "results" / name, encoding="utf-8")))


def ratios(name):
    """(comparison, condition) -> ratio and interval, from the tables the analysis wrote."""
    out = {}
    for line in (ROOT / "results" / name).read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) >= 5 and " to " in cells[3]:
            out[cells[0].split(" (target")[0], cells[1]] = (float(cells[2]), *map(float, cells[3].split(" to ")))
    return out


PAPER, AGAIN, OURS = "JPS-DWA adaptive", "JPS-DWA replanning", "Proposed"
flat = [r for r in read("trips.csv")]
wheels = [dict(r, blocking_s=r["nominal"], share_long="0.5") for r in read("webots_trips.csv")]
assert len(flat) == 1320 and all(r["reached"] == "True" and r["collisions"] == "0" for r in flat)
assert len(wheels) == 360 and all(r["reached"] == "True" for r in wheels)
assert not any(int(r["violations"]) or int(r["crashes"]) for r in wheels if r["method"] == OURS)


def pick(data, method, blocking, right=False):
    share = {2: "0.1", 15: "0.9"}[blocking] if right else "0.5"
    rows = [r for r in data if r["method"] == method and r["blocking_s"] == str(blocking) and r["share_long"] == share]
    assert len(rows) == 60
    return rows


def median(data, method, blocking, right=False):
    return float(np.median([float(r["time_s"]) for r in pick(data, method, blocking, right)]))


def per_km(data, method, col, right=False):
    rows = pick(data, method, 2, right) + pick(data, method, 15, right)
    return sum(int(r[col]) for r in rows) / sum(float(r["driven_m"]) for r in rows) * 1000


two, web = ratios("summary.md"), ratios("webots.md")


def change(r):
    """0.89 -> −11%"""
    d = round(100 * (r - 1))
    return f"{'−' if d < 0 else '+'}{abs(d)}%"


def between(r):
    return f"{change(r[1])} {'to' if EN else 'până la'} {change(r[2])}"


H1, H2, H3 = "H1 route changes vs no hysteresis", "H2 median time vs JPS-DWA adaptive", "H3 violations vs fixed-horizon check"
SHORT, LONG = "2 s, both", "15 s, both"
right = [two["H2 with records from the right site, vs JPS-DWA adaptive", f"15 s, {l} ms"][0] for l in (50, 250)]
brake = {(r["friction"], r["load"], r["braking"]): float(r["deceleration"]) for r in read("webots_brake.csv")}
assert min(v for (f, _, k), v in brake.items() if k == "ramp" and float(f) >= 0.15) >= 0.8 > brake["0.1", "none", "ramp"]
crashes = sum(int(r["crashes"]) for r in wheels)

# ---- document set-up
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.3)
sec.top_margin = sec.bottom_margin = Cm(2.2)


def font(style, size, bold=None, color=None, before=0, after=6, keep=False):
    s = doc.styles[style]
    s.font.name, s.font.size, s.font.bold = "Calibri", Pt(size), bold
    fonts = s.element.get_or_add_rPr().get_or_add_rFonts()
    for a in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
        fonts.attrib.pop(qn("w:" + a), None)
    fonts.set(qn("w:eastAsia"), "Calibri")
    if color is not None:
        s.font.color.rgb = color
    s.paragraph_format.space_before, s.paragraph_format.space_after = Pt(before), Pt(after)
    s.paragraph_format.keep_with_next = keep


font("Normal", 11, after=7)
doc.styles["Normal"].paragraph_format.line_spacing = 1.12
lang = OxmlElement("w:lang")
lang.set(qn("w:val"), "en-GB" if EN else "ro-RO")
doc.styles["Normal"].element.get_or_add_rPr().append(lang)
font("Title", 25, True, BLUE, 0, 4)
font("Subtitle", 13, False, RGBColor(0x55, 0x5B, 0x66), 0, 14)
font("Heading 1", 16, True, BLUE, 18, 6, True)
font("Heading 2", 12.5, True, RGBColor(0x33, 0x33, 0x33), 10, 4, True)
font("Caption", 9.5, False, RGBColor(0x55, 0x5B, 0x66), 3, 12)
font("List Bullet", 11, after=4)
font("List Number", 11, after=4)


def para(text, style=None):
    """**bold** is the only markup."""
    p = doc.add_paragraph(style=style)
    for i, part in enumerate(text.split("**")):
        p.add_run(part).bold = True if i % 2 else None
    return p


def bullets(*items, style="List Bullet"):
    for t in items:
        para(t, style)


def formula(text):
    p = doc.add_paragraph()
    m = "http://schemas.openxmlformats.org/officeDocument/2006/math"
    p._p.append(parse_xml(f'<m:oMathPara xmlns:m="{m}"><m:oMath><m:r><m:t xml:space="preserve">{text}</m:t></m:r></m:oMath></m:oMathPara>'))


FIGURE, TABLE = ("Figure", "Table") if EN else ("Figura", "Tabelul")
count = {FIGURE: 0, TABLE: 0}


def caption(kind, text, keep=False):
    count[kind] += 1
    p = doc.add_paragraph(f"{kind} {count[kind]}. {text}", style="Caption")
    p.paragraph_format.keep_with_next = keep


def picture(source, width, text, alt):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_after = Pt(0)
    shape = p.add_run().add_picture(source if isinstance(source, io.BytesIO) else str(ROOT / source), width=Cm(width))
    shape._inline.docPr.set("descr", alt)
    caption(FIGURE, text)


def table(text, header, rows, widths, strong=()):
    caption(TABLE, text, True)
    t = doc.add_table(rows=1 + len(rows), cols=len(header))
    t.style, t.alignment, t.autofit = "Table Grid", WD_TABLE_ALIGNMENT.CENTER, False
    for i, row in enumerate([header] + rows):
        tr = t.rows[i]._tr.get_or_add_trPr()
        tr.append(OxmlElement("w:cantSplit"))
        if i == 0:
            tr.append(OxmlElement("w:tblHeader"))
        for j, value in enumerate(row):
            cell = t.cell(i, j)
            cell.width = Cm(widths[j])
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = i < len(rows)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(value)
            run.font.size, run.bold = Pt(10), i == 0 or i - 1 in strong
            if i == 0:
                run.font.color.rgb = RGBColor(255, 255, 255)
            fill = "1F4E8C" if i == 0 else "E6EEF8" if i - 1 in strong else None
            if fill:
                shd = OxmlElement("w:shd")
                for k, v in (("val", "clear"), ("color", "auto"), ("fill", fill)):
                    shd.set(qn("w:" + k), v)
                cell._tc.get_or_add_tcPr().append(shd)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def chart():
    names = [("Metoda din articol", "Published method"), ("Ocolește mereu", "Always detours"), ("Metoda propusă", "Proposed"),
             ("Propusă, istoric din același loc", "Proposed, records from the same site"), ("Știe durata exactă", "Knows the exact time")]
    keys = [(PAPER, False), (AGAIN, False), (OURS, False), (OURS, True), ("Oracle", False)]
    plt.rcParams.update({"font.size": 11, "font.family": "Calibri", "axes.spines.top": False, "axes.spines.right": False, "axes.spines.bottom": False})
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.1), sharey=True, layout="constrained")
    for ax, blocking in zip(axes, (2, 15)):
        v = [median(flat, m, blocking, right) for m, right in keys]
        bars = ax.barh(range(5), v, 0.62, color=["#B4BAC4", "#B4BAC4", "#1F4E8C", "#1F4E8C", "#B4BAC4"])
        ax.bar_label(bars, fmt=lambda x: num(x), padding=3)
        ax.set_title(f"Blockages of about {blocking} s" if EN else f"Blocaje de circa {blocking} s", loc="left", fontsize=11.5)
        ax.set_yticks(range(5), [n[EN] for n in names])
        ax.set_xticks([])
        ax.set_xlim(0, 72)
        ax.tick_params(length=0)
    axes[0].invert_yaxis()
    out = io.BytesIO()
    fig.savefig(out, dpi=200)
    out.seek(0)
    return out


def tables(names, header):
    """The same table for the 2-D study and for Webots."""
    def rows(data, keys):
        return [[names[k], num(median(data, k[0], 2, k[1])), num(median(data, k[0], 15, k[1])),
                 num(per_km(data, k[0], "changes", k[1])), num(per_km(data, k[0], "violations", k[1]))] for k in keys]
    return rows, header


def code():
    for line in ("uv sync", "uv run pytest", "uv run python experiments/run.py", "uv run python experiments/analyze.py", "uv run python webots/run.py trips --seeds 30", "uv run python webots/compare.py"):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent, p.paragraph_format.space_after = Cm(0.8), Pt(1)
        r = p.add_run(line)
        r.font.name, r.font.size = "Consolas", Pt(10)


# footer with the page number
p = sec.footer.paragraphs[0]
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
for kind, text in (("begin", None), (None, "PAGE"), ("end", None)):
    r = p.add_run()
    e = OxmlElement("w:fldChar" if kind else "w:instrText")
    if kind:
        e.set(qn("w:fldCharType"), kind)
    else:
        e.text = text
    r._r.append(e)

# ---- text
def romanian():
    doc.core_properties.title = "Când merită ca un robot să aștepte la un culoar blocat?"
    doc.add_paragraph("Când merită ca un robot să aștepte la un culoar blocat?", style="Title")
    doc.add_paragraph(f"Reimplementare, metodă nouă și simulare. Problema P075, decembrie 2026, {AUTHOR}", style="Subtitle")

    doc.add_heading("Rezumat", 1)
    para("Un robot de depozit găsește culoarul blocat de un cărucior. Așteaptă sau ocolește? Metoda publicată de la care pornește problema nu își schimbă niciodată traseul, deci așteaptă mereu. Am reimplementat-o după ecuații și am comparat-o cu un robot care estimează cât va mai dura blocajul.")
    para(f"**Estimarea ajută doar dacă robotul cunoaște locul.** Cu istoric din același loc, robotul câștigă {num(100 * (1 - max(right)))}–{num(100 * (1 - min(right)))}% din timp la blocaje lungi. Cu istoric amestecat, câștigul nu e semnificativ.")
    para(f"**Câștigul sigur este siguranța.** Verificarea întregului drum de frânare reduce cu {num(100 * (1 - two[H3, 'all'][0]))}% trecerile prea apropiate de cărucior. În simularea fizică din Webots, robotul propus nu a trecut niciodată prea aproape.")

    doc.add_heading("1. Problema", 1)
    para("Robotul are un traseu global, calculat pe hartă, și un regulator local care alege vitezele. Când un cărucior oprește culoarul, traseul global devine blocat. Dacă robotul ocolește imediat, poate face un drum lung degeaba. Dacă așteaptă, poate pierde mult timp.")
    para("Raportul P075 propune trei ipoteze:")
    bullets("**H1.** O regulă cu histerezis reduce la jumătate schimbările de rută.",
            "**H2.** Estimarea duratei blocajului scurtează durata mediană a drumului cu 15% față de metoda JPS–DWA adaptivă.",
            "**H3.** Verificarea drumului de frânare reduce cu 80% încălcările distanței minime, față de o verificare pe un orizont fix.")

    doc.add_heading("2. Metoda din articol", 1)
    para("Gao și colaboratorii [1] combină căutarea Jump Point Search (JPS) pentru traseul global cu metoda ferestrei dinamice (DWA) pentru viteze. Ponderile DWA se adaptează la densitatea obstacolelor, la curbura traseului și la spațiul de manevră.")
    para("Traseul global se calculează **o singură dată**, la pornire (Fig. 2 din articol). Regulatorul local ocolește obstacolele pe lângă care are loc. Pe un culoar prea îngust, robotul poate doar să aștepte.")
    para("Autorii nu publică codul sau datele. Implementarea noastră urmează ecuațiile 2–32 și Tabelul 1, dar nu este programul lor.")

    doc.add_heading("3. Metoda propusă", 1)
    doc.add_heading("Cât va mai dura blocajul", 2)
    para("Robotul are un istoric cu 200 de blocaje. Un sfert dintre ele nu au fost urmărite până la capăt. Estimatorul Kaplan–Meier folosește și aceste observații incomplete și dă probabilitatea S(t) ca un blocaj să dureze mai mult de t.")
    doc.add_heading("Așteaptă sau pleacă", 2)
    para("La fiecare moment t, robotul compară plecarea acum, cu costul D(t), cu încă un pas de așteptare Δ. Culoarul se eliberează în acest pas cu probabilitatea p(t), iar F este timpul rămas pe drumul liber:")
    formula("p(t) = 1 − S(t+Δ)/S(t)")
    formula("V(t) = min{ D(t),  Δ + p(t)·F(t+Δ) + (1 − p(t))·V(t+Δ) }")
    para("O schimbare de rută costă în plus 1 s și trebuie să fie mai bună de trei ori la rând. Acesta este histerezisul.")
    doc.add_heading("Verificarea frânării", 2)
    para("Pentru viteza v, întârzierea τ și decelerația A, robotul se oprește după:")
    formula("s = v·τ + v²/(2A)")
    para("O comandă este permisă doar dacă, pe tot acest drum, robotul rămâne în afara zonei în care poate ajunge căruciorul între timp. Zona crește și cu vechimea ultimei observații.")

    doc.add_heading("4. Experimentul", 1)
    bullets("Depozit simulat de 6,5 × 9 m, cu 30 de trasee aleatoare. Toate metodele parcurg aceleași trasee.",
            "Blocaje de circa 2 s sau 15 s și întârzieri ale senzorului de 50 sau 250 ms.",
            "1.320 de drumuri. Toate au ajuns la țintă, fără coliziuni.",
            "O încălcare înseamnă că robotul, în mișcare, se apropie la mai puțin de circa 5 cm de cărucior.",
            "Comparații pe perechi: testele Friedman și Wilcoxon, cu ajustare Holm, și intervale de 95% prin bootstrap.")

    doc.add_heading("5. Rezultate", 1)
    table("Ipotezele din raport. Procentele arată schimbarea față de metoda de comparație.", ["Ipoteza", "Rezultat", "Verdict"],
          [["H1. Mai puține schimbări de rută (țintă −50%)", f"{change(two[H1, SHORT][0])} la blocaje scurte, {change(two[H1, LONG][0])} la cele lungi", "doar la cele scurte"],
           ["H2. Drum mai scurt ca durată (țintă −15%)", f"{change(two[H2, SHORT][0])} la blocaje scurte, {change(two[H2, LONG][0])} la cele lungi ({between(two[H2, LONG])})", "nu se confirmă"],
           ["H3. Mai puține încălcări ale distanței (țintă −80%)", f"{change(two[H3, 'all'][0])} ({between(two[H3, 'all'])})", "se confirmă"]], [5.8, 6.6, 3.6])
    picture(chart(), 16, "Durata mediană a drumului, în secunde. Albastru: metoda propusă.", "Bare orizontale cu durata mediană pentru cinci metode, la blocaje scurte și lungi")
    rows, header = tables({(PAPER, False): "Metoda din articol", (AGAIN, False): "Ocolește mereu", (OURS, False): "Propusă", (OURS, True): "Propusă, istoric din același loc", ("Timeout rule", False): "Așteaptă cât ocolirea, apoi pleacă"},
                          ["Metodă", "Timp, 2 s (s)", "Timp, 15 s (s)", "Schimbări / km", "Încălcări / km"])
    table("Mediane ale duratei și numărul de evenimente pe kilometru, în studiul 2D.", header,
          rows(flat, [(PAPER, False), (AGAIN, False), (OURS, False), (OURS, True), ("Timeout rule", False)]), [5.8, 2.5, 2.6, 2.7, 2.6], strong=(2,))
    doc.add_heading("De ce câștigul de timp e mic", 2)
    bullets("**Prudența costă.** Robotul propus oprește când un cărucior iese din nișă. Robotul care ocolește mereu se strecoară pe lângă el, uneori la mai puțin de 1 cm.",
            "**Istoricul amestecat îl face să ezite.** Robotul așteaptă întâi ca să afle ce fel de blocaj este. Cu istoric dintr-un loc nepotrivit, câștigul dispare.",
            "**O regulă simplă este un rival serios.** „Așteaptă cât ar costa ocolirea, apoi pleacă” e puțin mai rapidă la blocaje scurte, dar mult mai lentă la cele lungi.")

    doc.add_heading("6. Simularea în Webots", 1)
    para("Aceleași 30 de trasee, cu același cod de decizie, au fost repetate cu motoare, frecare și contact. Cărucioarele sunt găsite de un lidar simulat, cu zgomot de 1 cm. Robotul este modelul MitCad din proiectul P033 [3].")
    picture("docs/webots.png", 16.2, "Depozitul simulat (stânga) și robotul propus, care așteaptă în fața căruciorului (dreapta). Punctele albastre arată traseul.", "Vedere de sus a depozitului și un detaliu cu robotul oprit lângă un cărucior portocaliu")
    names = {(PAPER, False): "Metoda din articol", (AGAIN, False): "Ocolește mereu", (OURS, False): "Propusă"}
    rows, header = tables(names, header)
    table("Rezultatele din Webots, 360 de drumuri.", header, rows(wheels, list(names)), [5.8, 2.5, 2.6, 2.7, 2.6], strong=(2,))
    bullets("Toate cele 360 de drumuri au ajuns la țintă.",
            f"Robotul propus nu a avut nicio încălcare și nicio atingere. Robotul care ocolește mereu a atins un cărucior de {'două' if crashes == 2 else crashes} ori, pe același traseu.",
            f"Câștigul de timp scade: {change(web[H2, SHORT][0])} la blocaje scurte și {change(web[H2, LONG][0])} la cele lungi ({between(web[H2, LONG])}), față de metoda din articol. H2 nu se confirmă nici aici.",
            "În Webots am folosit doar istoricul amestecat. Câștigul cu istoric din același loc este verificat numai în 2D.")
    doc.add_heading("Frânarea", 2)
    para(f"Verificarea de siguranță presupune o decelerație de 0,8 m/s². În simulare, robotul o atinge pentru frecări de cel puțin 0,15, cu sau fără o sarcină de 1 kg, centrată sau deplasată cu 4 cm. La frecare 0,1 atinge doar {num(brake['0.1', 'none', 'ramp'], 2)} m/s², deci verificarea ar promite prea mult.")

    doc.add_heading("7. O observație despre articol", 1)
    para("Factorul de direcție din ecuația 6 ar trebui să varieze între 0,85 și 1,20, după unghiul Δθ dintre direcția țintei și cea mai apropiată dintre 16 direcții de referință. Aceste direcții sunt la π/8 una de alta, deci:")
    formula("Δθ ≤ π/16   ⇒   k = 0,85")
    para("Factorul este deci mereu 0,85. Așa cum este tipărită, formula doar micșorează distanța Manhattan, fără să țină cont de direcție. Tot ajută, fiindcă distanța Manhattan supraestimează mersul pe diagonală: pe 500 de hărți aleatoare, drumurile sunt în medie cu 0,3% mai lungi decât cel mai scurt, față de 2,6% fără factor.")
    para("Observația **nu dovedește că rezultatele autorilor sunt greșite**. Codul lor poate diferi de ecuația tipărită. Ea nu influențează nici rezultatele de mai sus.")

    doc.add_heading("8. Limitări", 1)
    bullets("Totul este simulare. Vitezele cărucioarelor, duratele blocajelor, masele și frecările sunt presupuse, nu măsurate.",
            "Robotul își cunoaște exact poziția și știe din ce nișă poate ieși fiecare cărucior.",
            "Robotul este rotund. Raportul cere și încărcături care ies din gabarit, pe care nu le-am modelat.",
            "Observațiile incomplete din istoric sunt alese la întâmplare. Nu am testat cazul în care chiar deciziile robotului le întrerup.",
            "Articolul nu precizează câteva detalii, de exemplu scalarea scorurilor. Le-am ales noi. Alte variante au schimbat medianele cu cel mult 1,5 s.")

    doc.add_heading("9. Concluzii și pași următori", 1)
    para("Verificarea frânării merită folosită oricum: aduce un câștig mare de siguranță pentru puțin timp pierdut. Estimarea duratei merită doar cu date din același loc.")
    bullets("Măsurăm frânarea și duratele reale ale blocajelor, pe un robot fizic.", "Adăugăm erori de poziție și încărcături care ies din gabarit.",
            "Întrebăm autorii dacă programul lor folosește ecuația 6 așa cum este tipărită.", style="List Number")

    doc.add_heading("Anexă: cum se rulează", 1)
    para("Sunt necesare uv și, pentru ultimele două comenzi, Webots R2025a. Comenzile se dau din folderul proiectului:")
    code()
    doc.add_heading("Bibliografie", 1)
    para("[1] C. Gao, H. Ding, D. Zhang, Y. Wu, „Improved JPS and DWA path planning algorithm for mobile robots”, Mechatronics, vol. 118, 103540, 2026. doi.org/10.1016/j.mechatronics.2026.103540")
    para("[2] „Provocările roboticii în perioada următoare”, raport, decembrie 2026, problema P075.")
    para("[3] Proiectul P033, robotul și simularea Grover: github.com/vladresi/grover-pathfinding")


def english():
    doc.core_properties.title = "When should a robot wait at a blocked aisle?"
    doc.add_paragraph("When should a robot wait at a blocked aisle?", style="Title")
    doc.add_paragraph(f"Reimplementation, new method and simulation. Problem P075, December 2026, {AUTHOR}", style="Subtitle")

    doc.add_heading("Summary", 1)
    para("A warehouse robot finds its aisle blocked by a cart. Should it wait or take another route? The published method behind this problem never changes its route, so it always waits. We reimplemented it from its equations and compared it with a robot that estimates how long the blockage will last.")
    para(f"**The estimate only helps if the robot knows the place.** With records from the same site, the robot saves {num(100 * (1 - max(right)))}–{num(100 * (1 - min(right)))}% of the time on long blockages. With mixed records, the gain is not significant.")
    para(f"**The certain gain is safety.** Checking the whole braking path cuts passes too close to the cart by {num(100 * (1 - two[H3, 'all'][0]))}%. In the physical simulation in Webots, the proposed robot never came too close.")

    doc.add_heading("1. The problem", 1)
    para("The robot has a global route, computed on the map, and a local controller that chooses the speeds. When a cart stops in the aisle, the global route is blocked. A robot that detours at once may drive a long way for nothing. A robot that waits may lose a lot of time.")
    para("The P075 report proposes three hypotheses:")
    bullets("**H1.** A rule with hysteresis halves the number of route changes.",
            "**H2.** Estimating the blocking time shortens the median trip time by 15% compared with the adaptive JPS–DWA method.",
            "**H3.** Checking the braking path cuts violations of the minimum distance by 80% compared with a check over a fixed horizon.")

    doc.add_heading("2. The method of the article", 1)
    para("Gao et al. [1] combine Jump Point Search (JPS) for the global route with the dynamic window approach (DWA) for the speeds. The DWA weights adapt to the obstacle density, the curvature of the path and the room to manoeuvre.")
    para("The global route is computed **only once**, at the start (Fig. 2 of the article). The local controller drives around obstacles where there is room. In an aisle that is too narrow, the robot can only wait.")
    para("The authors do not publish their code or data. Our implementation follows equations 2–32 and Table 1, but it is not their program.")

    doc.add_heading("3. The proposed method", 1)
    doc.add_heading("How much longer the blockage will last", 2)
    para("The robot has records of 200 blockages. A quarter of them were not watched to the end. The Kaplan–Meier estimator uses these incomplete records too, and gives the probability S(t) that a blockage lasts longer than t.")
    doc.add_heading("Wait or leave", 2)
    para("At every moment t, the robot compares leaving now, at cost D(t), with waiting one more step Δ. The aisle clears during that step with probability p(t), and F is the time left on the free route:")
    formula("p(t) = 1 − S(t+Δ)/S(t)")
    formula("V(t) = min{ D(t),  Δ + p(t)·F(t+Δ) + (1 − p(t))·V(t+Δ) }")
    para("A route change costs 1 s extra and has to be better three times in a row. This is the hysteresis.")
    doc.add_heading("The braking check", 2)
    para("At speed v, with delay τ and deceleration A, the robot stops after:")
    formula("s = v·τ + v²/(2A)")
    para("A command is allowed only if, along this whole path, the robot stays outside the area that the cart can reach in the meantime. The area also grows with the age of the last sighting.")

    doc.add_heading("4. The experiment", 1)
    bullets("A simulated 6.5 × 9 m warehouse with 30 random routes. All methods drive the same routes.",
            "Blockages of about 2 s or 15 s, and sensor delays of 50 or 250 ms.",
            "1,320 trips. All of them reached the goal without a collision.",
            "A violation means that the robot, while moving, comes closer than about 5 cm to a cart.",
            "Paired comparisons: Friedman and Wilcoxon tests with Holm adjustment, and 95% bootstrap intervals.")

    doc.add_heading("5. Results", 1)
    table("The hypotheses of the report. Percentages show the change relative to the comparison method.", ["Hypothesis", "Result", "Verdict"],
          [["H1. Fewer route changes (target −50%)", f"{change(two[H1, SHORT][0])} with short blockages, {change(two[H1, LONG][0])} with long ones", "only for short ones"],
           ["H2. Shorter trip time (target −15%)", f"{change(two[H2, SHORT][0])} with short blockages, {change(two[H2, LONG][0])} with long ones ({between(two[H2, LONG])})", "not confirmed"],
           ["H3. Fewer distance violations (target −80%)", f"{change(two[H3, 'all'][0])} ({between(two[H3, 'all'])})", "confirmed"]], [5.8, 6.6, 3.6])
    picture(chart(), 16, "Median trip time in seconds. Blue: the proposed method.", "Horizontal bars with the median trip time of five methods, for short and long blockages")
    rows, header = tables({(PAPER, False): "Published method", (AGAIN, False): "Always detours", (OURS, False): "Proposed", (OURS, True): "Proposed, records from the same site", ("Timeout rule", False): "Waits as long as the detour costs"},
                          ["Method", "Time, 2 s (s)", "Time, 15 s (s)", "Changes / km", "Violations / km"])
    table("Median trip times and events per kilometre in the 2-D study.", header,
          rows(flat, [(PAPER, False), (AGAIN, False), (OURS, False), (OURS, True), ("Timeout rule", False)]), [5.8, 2.5, 2.6, 2.7, 2.6], strong=(2,))
    doc.add_heading("Why the gain in time is small", 2)
    bullets("**Caution has a cost.** The proposed robot stops when a cart comes out of its niche. The robot that always detours slips past it, sometimes with less than 1 cm to spare.",
            "**Mixed records make it hesitate.** The robot first waits to find out which kind of blockage this is. With records from the wrong site, the gain disappears.",
            "**A simple rule is a serious rival.** “Wait as long as the detour would cost, then leave” is slightly faster on short blockages, but much slower on long ones.")

    doc.add_heading("6. Simulation in Webots", 1)
    para("The same 30 routes, with the same decision code, were repeated with motors, friction and contact. The carts are found by a simulated lidar with 1 cm of noise. The robot is the MitCad model from project P033 [3].")
    picture("docs/webots.png", 16.2, "The simulated warehouse (left) and the proposed robot waiting in front of a cart (right). The blue dots show the route.", "Top view of the warehouse and a detail of the robot standing next to an orange cart")
    names = {(PAPER, False): "Published method", (AGAIN, False): "Always detours", (OURS, False): "Proposed"}
    rows, header = tables(names, header)
    table("Webots results, 360 trips.", header, rows(wheels, list(names)), [5.8, 2.5, 2.6, 2.7, 2.6], strong=(2,))
    bullets("All 360 trips reached the goal.",
            f"The proposed robot had no violations and no contacts. The robot that always detours touched a cart {'twice' if crashes == 2 else f'{crashes} times'}, both on the same route.",
            f"The gain in time shrinks: {change(web[H2, SHORT][0])} with short blockages and {change(web[H2, LONG][0])} with long ones ({between(web[H2, LONG])}), compared with the published method. H2 is not confirmed here either.",
            "In Webots we only used the mixed records. The gain with records from the same site was tested in 2-D only.")
    doc.add_heading("Braking", 2)
    para(f"The safety check assumes a deceleration of 0.8 m/s². In the simulation the robot reaches it for friction coefficients of at least 0.15, with or without a 1 kg load, centred or shifted by 4 cm. At 0.1 it only reaches {num(brake['0.1', 'none', 'ramp'], 2)} m/s², so the check would promise too much.")

    doc.add_heading("7. A note on the article", 1)
    para("The direction factor of equation 6 should vary between 0.85 and 1.20, depending on the angle Δθ between the direction to the goal and the nearest of 16 reference directions. These directions lie π/8 apart, so:")
    formula("Δθ ≤ π/16   ⇒   k = 0.85")
    para("The factor is therefore always 0.85. As printed, the formula only shrinks the Manhattan distance and takes no account of the direction. It still helps, because the Manhattan distance overestimates diagonal moves: on 500 random maps, paths are on average 0.3% longer than the shortest one, against 2.6% without the factor.")
    para("This **does not prove that the authors' results are wrong**. Their code may differ from the printed equation. It does not affect the results above either.")

    doc.add_heading("8. Limitations", 1)
    bullets("Everything is simulated. Cart speeds, blocking times, masses and friction are assumed, not measured.",
            "The robot knows its exact position and knows which niche each cart can come out of.",
            "The robot is round. The report also asks for loads that stick out, which we did not model.",
            "The incomplete records are chosen at random. We did not test the case where the robot's own decisions interrupt them.",
            "The article leaves some details open, for example how the scores are scaled. We chose them. Other choices moved the medians by at most 1.5 s.")

    doc.add_heading("9. Conclusions and next steps", 1)
    para("The braking check is worth using in any case: it brings a large gain in safety for little lost time. Estimating the blocking time is only worth it with data from the same site.")
    bullets("Measure braking and real blocking times on a physical robot.", "Add position errors and loads that stick out.",
            "Ask the authors whether their program uses equation 6 as printed.", style="List Number")

    doc.add_heading("Appendix: how to run it", 1)
    para("uv is required and, for the last two commands, Webots R2025a. Run the commands from the project folder:")
    code()
    doc.add_heading("References", 1)
    para("[1] C. Gao, H. Ding, D. Zhang, Y. Wu, “Improved JPS and DWA path planning algorithm for mobile robots”, Mechatronics, vol. 118, 103540, 2026. doi.org/10.1016/j.mechatronics.2026.103540")
    para("[2] “Provocările roboticii în perioada următoare” (Challenges of robotics in the coming period, in Romanian), report, December 2026, problem P075.")
    para("[3] Project P033, the robot and the Grover simulation: github.com/vladresi/grover-pathfinding")


doc.core_properties.author = ""
doc.core_properties.language = "en-GB" if EN else "ro-RO"
(english if EN else romanian)()
doc.save(ROOT / "docs" / ("Wait-or-detour-report.docx" if EN else "Documentatie-asteapta-sau-ocoleste.docx"))
