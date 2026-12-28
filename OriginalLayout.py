"""Reuse the original one-page layout. No personal data is bundled."""
from pathlib import Path
import re
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject, DecodedStreamObject, RectangleObject
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase.pdfmetrics import stringWidth

def render(source, destination, summary, phone=''):
    source, destination = Path(source), Path(destination)
    if source.resolve() == destination.resolve():
        raise ValueError('Use a new output path')
    if re.search(r'\b(?:bilingual|french)\b',summary,re.I):
        raise ValueError('Language claims excluded')
    reader = PdfReader(source)
    if len(reader.pages)!=1:
        raise ValueError('Expected the approved single-page template')
    writer = PdfWriter()
    writer.clone_document_from_reader(reader)
    page = writer.pages[0]
    raw = page.get_contents().get_data()
    start = b'1 0 0 1 50.64 634.5 cm\nq\n0 0 0 rg\nBT 1 0 0 1 0 45.2 Tm /F1 8.3 Tf 10.7 TL '
    if raw.count(start)!=1 or b'(PROFESSIONAL SUMMARY)' not in raw:
        raise ValueError('Unexpected layout. Review the new template before use.')
    a=raw.index(start)+len(start)
    b=raw.index(b' ET\n',a)
    lines=simpleSplit(' '.join(summary.split()),'Helvetica',8.3,510.72)
    if not 4<=len(lines)<=5:
        raise ValueError('Write a four or five line summary')
    ops=[]
    for n,line in enumerate(lines):
        gap=510.72-stringWidth(line,'Helvetica',8.3)
        if gap<-.01:raise ValueError('Summary overflow')
        space=gap/max(1,line.count(' ')) if n<len(lines)-1 else 0
        literal=line.replace('\\','\\\\').replace('(','\\(').replace(')','\\)')
        ops.append(f'{space:.6f} Tw ({literal}) Tj T* 0 Tw')
    initial=reader.pages[0].extract_text().split('PROFESSIONAL SUMMARY')[-1].split('TECHNICAL SKILLS')[0]
    if ' '.join(initial.split())!=' '.join(summary.split()):
        raw=raw[:a]+' '.join(ops).encode('cp1252')+raw[b:]
    if phone:
        if not re.fullmatch(r'[\d +-]{7,20}',phone):raise ValueError('Check phone')
        added=phone+' | '
        shift=stringWidth(added,'Helvetica',7.5)/2
        marker=b'80.23125 0 Td 10 TL /F1 7.5 Tf 0 0 0 rg ('
        if raw.count(marker)!=1:raise ValueError('Contact line changed')
        pos=raw.index(marker)+len(marker)
        pos=raw.index(b' | ',pos)+3
        raw=raw[:pos]+added.encode('ascii')+raw[pos:]
        raw=raw.replace(b'80.23125 0 Td',f'{80.23125-shift:.6f} 0 Td'.encode(),2)
        for item in page.annotations or []:
            link=item.get_object()
            x,y,r,t=map(float,link['/Rect'])
            if y>710:link[NameObject('/Rect')]=RectangleObject([x+shift,y,r+shift,t])
    stream=DecodedStreamObject()
    stream.set_data(raw)
    page.replace_contents(stream)
    with destination.open('wb') as f:writer.write(f)
    output=PdfReader(destination).pages[0].extract_text()
    if ' '.join(summary.split()) not in ' '.join(output.split()):
        raise ValueError('Summary failed text verification')
    if phone and phone not in output:raise ValueError('Phone failed text verification')
