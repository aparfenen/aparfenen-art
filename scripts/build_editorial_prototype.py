#!/usr/bin/env python3
"""A visually curated reading prototype, separate from the complete catalog.

Source images are copied byte-for-byte to book-work/reproductions/source-copies.
Approved corrections may be placed in corrected/ using the same stable filenames.
The current build makes no automatic exposure or white-balance assumptions.
"""
import csv
import hashlib
import json
import shutil
from html import escape
from pathlib import Path

from PIL import Image
from pypdf import PdfReader
from reportlab import rl_config
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

rl_config.useA85 = False
ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'book-work'
SOURCE = WORK / 'reproductions/source-copies'
CORRECTED = WORK / 'reproductions/corrected'
for folder in [SOURCE, CORRECTED, WORK / 'review', ROOT / 'output/pdf']:
    folder.mkdir(parents=True, exist_ok=True)
FONTDIR = Path.home() / '.cache/codex-runtimes/codex-primary-runtime/dependencies/native/libreoffice-headless/libreoffice/LibreOfficeDev.app/Contents/Resources/fonts/truetype'
for name, filename in [('Book', 'LiberationSerif-Regular.ttf'), ('BookItalic', 'LiberationSerif-Italic.ttf'), ('UI', 'LiberationSans-Regular.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(FONTDIR / filename)))

records = list(csv.DictReader((ROOT / 'gallery_metadata.csv').open()))
by_title = {r['title']: r for r in records if r['visible'].strip().lower() == 'yes'}
W, H, M = 612, 792, 42
INK, GRAY, VIOLET, RULE = '#373630', '#706F68', '#786F90', '#DDD8CF'
OUT = ROOT / 'output/pdf/anna-parfenenkova-editorial-prototype.pdf'
c = canvas.Canvas(str(OUT), pagesize=(W, H), pageCompression=1)
c.setTitle('An Archive of Works - Editorial Prototype')
c.setAuthor('Anna Parfenenkova')
c.setSubject('Ways of seeing, ways of being - visual sequence and reproduction review')
c.setViewerPreference('DisplayDocTitle', 'true')
c.showOutline()
used = {}
layouts = []


def text(s, x, y, size=10, font='UI', color=INK):
    c.setFillColor(HexColor(color)); c.setFont(font, size); c.drawString(x, y, s)


def paragraph(s, x, top, width, size=12, font='Book', leading=None, color=INK):
    p = Paragraph(escape(s).replace('\n', '<br/>'), ParagraphStyle('p', fontName=font, fontSize=size, leading=leading or size * 1.35, textColor=HexColor(color)))
    _, h = p.wrap(width, 720)
    assert top-h >= 40, ('Text exceeds page', c.getPageNumber(), s)
    p.drawOn(c, x, top-h)
    return h


def start(kicker, title, note=None):
    page = c.getPageNumber()
    c.bookmarkPage('p'+str(page)); c.addOutlineEntry(title, 'p'+str(page), 0, False)
    text(kicker.upper(), M, 750, 8, color=VIOLET)
    paragraph(title, M, 720, 526, 28, leading=32)
    if note:
        paragraph(note, M, 674, 486, 11, 'BookItalic', 15, GRAY)
    layouts.append({'page': page, 'title': title, 'artworks': []})


def end(label='WAYS OF SEEING, WAYS OF BEING'):
    c.setStrokeColor(HexColor(RULE)); c.setLineWidth(.4); c.line(M, 39, W-M, 39)
    text(label, M, 24, 7, color=GRAY)
    c.setFont('UI', 8); c.drawRightString(W-M, 24, str(c.getPageNumber()))
    c.showPage()


def image(title, x, y, width, height, caption=True, caption_size=9):
    r = by_title[title]
    original = ROOT/'large'/r['category']/(Path(r['filename']).stem+'.jpg')
    assert original.is_file(), original
    key = hashlib.sha256(str(original.relative_to(ROOT)).encode()).hexdigest()[:10]
    filename = key+'.jpg'
    copy = SOURCE/filename
    if not copy.exists(): shutil.copy2(original, copy)
    assert hashlib.sha256(copy.read_bytes()).digest() == hashlib.sha256(original.read_bytes()).digest()
    corrected = CORRECTED/filename
    chosen = corrected if corrected.is_file() else copy
    with Image.open(chosen) as im:
        iw, ih = im.size
    scale = min(width/iw, height/ih)
    dw, dh = iw*scale, ih*scale
    c.drawImage(str(chosen), x+(width-dw)/2, y+(height-dh)/2, dw, dh)
    if title not in used:
        used[title] = {'id': len(used)+1, 'title':title, 'source':str(original.relative_to(ROOT)), 'source_sha256':hashlib.sha256(original.read_bytes()).hexdigest(), 'copy':str(copy.relative_to(ROOT)), 'corrected':str(corrected.relative_to(ROOT)), 'adjustment_status':'corrected copy supplied' if corrected.exists() else 'unaltered source copy', 'pages':[]}
    used[title]['pages'].append(c.getPageNumber())
    if layouts: layouts[-1]['artworks'].append(title)
    if caption:
        paragraph(f'{used[title]["id"]:02d}  {title}', x, y-9, width, caption_size, 'Book', caption_size*1.25)


def grid(titles, cols, top, bottom, gap_x=22, gap_y=40, caption_size=9):
    nrows = (len(titles)+cols-1)//cols
    cell_w = (W-2*M-gap_x*(cols-1))/cols
    cell_h = (top-bottom-gap_y*(nrows-1))/nrows
    for i, title in enumerate(titles):
        x = M+(i%cols)*(cell_w+gap_x)
        y = top-(i//cols+1)*cell_h-(i//cols)*gap_y
        image(title, x, y, cell_w, cell_h, caption_size=caption_size)


# A vector-and-original-image proof of the editable Canva cover arrangement.
# It remains sharp in the PDF; the Canva draft is delivered separately for review.
c.bookmarkPage('cover'); c.addOutlineEntry('Cover study', 'cover', 0, False)
text('ANNA PARFENENKOVA', M, 747, 9, color=VIOLET)
paragraph('An Archive\nof Works', M, 704, 528, 49, leading=49)
text('Ways of seeing, ways of being', M, 567, 15, 'BookItalic')
image('Her Majesty Refuses to Be a Metaphor', 48, 315, 130, 179, caption=False)
image('A Flower That Forgot It Was a Flower', 44, 108, 141, 180, caption=False)
image('Mediator', 241, 99, 329, 420, caption=False)
text('aparfenen.art', M, 45, 9, color=GRAY)
c.showPage()

start('An invitation', 'A little company in the looking')
paragraph('There is more than one way\nto see the world.', M, 620, 495, 31, 'BookItalic', 38, VIOLET)
paragraph('I hope you find pleasure in looking through these pages. Perhaps an image will lift your mood; perhaps another will feel familiar in a way you cannot quite explain.', M, 469, 418, 16, leading=23)
paragraph('You do not have to arrive at the same meaning I did. If a work keeps you company in a thought or a feeling, there is room for that here.', M, 338, 418, 16, leading=23)
paragraph('Anna', M, 217, 418, 20, 'BookItalic')
paragraph('Opening text: an editorial English draft based on the artist’s words in conversation; for her review.', M, 108, 430, 8, 'UI', 11, GRAY)
end('AN INVITATION')

start('01 / Becoming', 'A form still deciding')
image('Mediator', 172, 124, 398, 532, caption=False)
paragraph('Mediator', M, 181, 112, 17)
paragraph('“The flower occupies neither the world below, nor the space above it.”', M, 146, 112, 10, 'BookItalic', 14, GRAY)
end('BECOMING')

start('01 / Becoming', 'Three ways to unfold', 'The spiral returns. The form does not repeat.')
grid(['Her Majesty Refuses to Be a Metaphor','Autopsy','A Flower That Forgot It Was a Flower'], 3, 577, 190, gap_x=17)
paragraph('“This bloom seems to recall a different evolutionary history.”', M, 121, 480, 13, 'BookItalic', 18, VIOLET)
end('BECOMING')

start('02 / Open air', 'A place to let the eye rest')
image('Lavender’s Private Sunrise', M, 201, 528, 443, caption=False)
paragraph('Lavender’s Private Sunrise', M, 163, 500, 14)
paragraph('“The field made a small sun of its own and kept it close to the horizon.”', M, 132, 480, 12, 'BookItalic', 16, VIOLET)
end('OPEN AIR')

start('02 / Open air', 'Six small horizons', 'Water, violet, grass, distance. A page of changing weather.')
grid(['Lavender Weather','Fields That Forgot the Wind','Pastel Shoreline','Dunes and Reflections','Northern Morning','Quiet Morning'], 2, 624, 103, gap_y=40, caption_size=9)
end('SMALL STUDIES')

start('02 / Open air', 'The color of a passing thought', 'Four pencil studies, gathered at a scale close to the hand.')
grid(['Where the Light Rests','The Last Contour','Continental Silence','The Red Earth'], 2, 620, 115, gap_x=38, gap_y=52)
end('SMALL STUDIES')

start('03 / Close attention', 'A few marks are enough', 'A leaf, a weight, a flower, an eye. Small observations share a page.')
grid(['Interface','The Weight of Ripening','Field Notes on Fragility','Eye'], 2, 620, 113, gap_x=50, gap_y=51)
end('FROM THE SKETCHBOOK')

start('04 / Recognition', 'Where the body meets water')
image('Hands', 125, 111, 373, 523, caption=False)
paragraph('Hands', M, 81, 130, 13)
text('“Touching dissolution”', 287, 72, 11, 'BookItalic', VIOLET)
end('RECOGNITION')

start('04 / Recognition', 'Stillness and a gesture', 'Two different ways of being present.')
grid(['The Body as Waiting Room','Unassigned Motion'], 2, 609, 204, gap_x=38, caption_size=11)
paragraph('“She sits inside a sky that cannot decide its own weather.”', M, 124, 450, 13, 'BookItalic', 18, VIOLET)
end('RECOGNITION')

start('04 / Recognition', 'Near one another')
image('The Distance That Holds', M, 231, 528, 408, caption=False)
paragraph('The Distance That Holds', M, 179, 500, 16)
paragraph('“Neither cat appears to seek contact. Instead, they establish a shared field of attention.”', M, 138, 455, 13, 'BookItalic', 18, VIOLET)
end('RECOGNITION')

start('05 / Other lives', 'Watching, waiting, moving', 'Line and posture connect these studies across species and materials.')
grid(['The Geometry of Attention','Alone','Edge','Snail No. 1','The Waiting Phase','Bostonian seagull'], 2, 622, 99, gap_y=40, caption_size=9)
end('OTHER LIVES')

start('06 / Something to keep', 'Holding a small sun')
image('Holding a Small Sun', M, 270, 528, 337, caption=False)
paragraph('“It feels like touching something\nunstable but precious.”', M+34, 213, 456, 24, 'BookItalic', 30, VIOLET)
end('SOMETHING TO KEEP')

start('06 / Something to keep', 'Something good is beginning')
image('The Quiet Certainty Something Good is Beginning', M, 223, 528, 391, caption=False)
paragraph('The Quiet Certainty Something Good is Beginning', M, 168, 515, 15)
paragraph('“A pale glowing sun rises behind a ridge. Airy, hopeful, weightless.”', M, 128, 486, 12, 'BookItalic', 17, VIOLET)
end('SOMETHING TO KEEP')

# Preserve full factual metadata without making every reading page a catalog card.
items=list(used.values())
for part in range(2):
    start('The works / '+str(part+1), 'A small index of what you have seen')
    chunk=items[part*17:(part+1)*17]
    for i, item in enumerate(chunk):
        r=by_title[item['title']]
        x=M+(i//9)*274; top=644-(i%9)*62
        h=paragraph(f'{item["id"]:02d}  {r["title"]}', x, top, 253, 10, leading=11.5)
        meta=f'{r["show_date"]} · pp. '+', '.join(map(str, sorted(set(item['pages']))))
        paragraph(meta, x, top-h-3, 253, 7.3, 'UI', 9, GRAY)
        detail=f'{r["medium"] or "Medium not recorded"}\n{r["dimensions"] or "Dimensions not recorded"}'
        paragraph(detail, x, top-h-15, 253, 7.1, 'UI', 8.6, GRAY)
    end('WORKS INDEX')
assert len(items)<=34, len(items)

start('About this study', 'The book, in progress')
notes=[
('A way through the work', 'This is an editorial prototype, not the complete collection. The sequence gathers '+str(len(items))+' artworks by visual relationships: recurring curves, neighboring colors, shifts in scale, and changes in emotional intensity. Small studies share pages; selected works receive space of their own.'),
('The artist’s voice', 'Quotation marks identify excerpts from the artist’s existing artwork notes. The opening letter is a proposed English edit of her stated intention for this book. Page headings and connecting sentences are editorial suggestions.'),
('Reproductions', 'All images in this first layout proof are unaltered copies of existing gallery reproductions. Exposure and white-balance corrections are not yet applied. Separate source copies, correction slots, source checksums and page assignments are kept in the reproduction workspace. The physical paper tone is not assumed to be white.'),
('Cover study', 'The cover arrangement was developed in an editable Canva draft, using Mediator, Her Majesty Refuses to Be a Metaphor, and A Flower That Forgot It Was a Flower. This PDF reconstructs that arrangement with original images and embedded fonts for a sharp layout proof; it is not a Canva PDF export.'),
('Edition', 'October 2026 · US Letter · Anna Parfenenkova\naparfenen.art')]
y=633
for title,body in notes:
    text(title,M,y,12,'Book');y-=20
    y-=paragraph(body,M,y,494,10.5,leading=15)+27
end('EDITORIAL PROTOTYPE / 09 OCTOBER 2026')

paragraph('There is more than one\nway to see.', M, 464, 515, 36, 'BookItalic', 44, VIOLET)
text('ANNA PARFENENKOVA', M, 135, 9)
text('aparfenen.art', M, 109, 10, color=GRAY)
c.linkURL('https://aparfenen.github.io/aparfenen-art/', (M,100,M+180,128))
c.showPage();c.save()

reader=PdfReader(OUT)
assert len(reader.pages)==18
assert len(items)==31, len(items)
manifest={'prototype':str(OUT.relative_to(ROOT)),'pages':len(reader.pages),'artworks':len(items),'correction_policy':'No automatic image corrections. Await artist approval for reproducible non-generative exposure and white-balance trials.','canva_design':'DAHXiYQmt-Q','canva_transaction':'8181307184455862363','selection':items,'layouts':layouts}
(WORK/'selection-and-reproduction-manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False))
print(json.dumps({'pages':len(reader.pages),'artworks':len(items),'bytes':OUT.stat().st_size,'path':str(OUT)}))
