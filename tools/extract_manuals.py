from pathlib import Path
import pymupdf as pdf
import json,re,collections
ROOT=Path(__file__).resolve().parents[1]

def page_lines(d):
    pages=[]
    for p in d:
        lines=[]
        for b in p.get_text("dict",flags=0)["blocks"]:
            for l in b["lines"]:
                t=" ".join("".join(s["text"] for s in l["spans"]).split())
                if t:
                    s=max(l["spans"],key=lambda s:len(s["text"].strip()))
                    lines.append([*map(round,l["bbox"]),s["font"].split("+")[-1],round(s["size"],1),t])
        pages.append(lines)
    return pages

def bigbook(page,u,j):
    log=page.get_bboxlog()
    images=[(i,r) for i,(k,r) in enumerate(log) if k=='fill-image' and r[3]-r[1]>85 and 0.69<(r[2]-r[0])/(r[3]-r[1])<0.75]
    lines=collections.defaultdict(str)
    for span in page.get_texttrace():
        if 'CenturyGothicGrapeSEED' not in span['font']: continue
        for code,_,(x,y),box in span['chars']:
            if any(i>span['seqno'] and l<x<r and t<y<b for i,(l,t,r,b) in images): continue
            lines[span['seqno'],round(y)]+=chr(code)
    two=u in (2,6,7,8) or (u,j) in [(3,91),(5,94),(9,102),(10,99)]
    spans={s['seqno']:s for s in page.get_texttrace()}
    groups=collections.defaultdict(list)
    for (seq,y),t in lines.items():
        x=spans[seq]['bbox'][0]
        if not t.strip():continue
        if not two and x>380:continue

        column=int(two and x>377)
        side=x>(450 if column else (280 if two or (u,j)==(4,92) else 310))
        step=118 if u>=11 or (u,j)==(4,92) else (145 if u==6 else 122 if u==10 and two else 130 if two else 171)
        row=int((y-94)/step)
        groups[column,row,side].append((y,t.strip()))
    return ['\n'.join(t for y,t in sorted(groups[key])) for key in sorted(groups)]

def process(f):
    u=int(re.search(r'U\d+|GS\d+',f.name)[0].lstrip('GSU'))
    unit=f'U{u:02}'
    d=json.loads((ROOT/f'tools/__pycache__/{unit}.json').read_text())
    doc=pdf.open(f)
    d=page_lines(doc)
    v,p=next((i,p) for i,p in enumerate(d) if i>45 and any('Overview' in t for *_,t in p))
    bottom=next(y for x,y,a,b,fnt,s,t in p if t=='Phonograms')
    words=[t for x,y,a,b,font,s,t in sorted(p) if x<265 and 159<=y<bottom and 'Century' in font]
    k,p=next((i,p) for i,p in enumerate(d) if any(t=='[STORY]' for *_,t in p))
    cats=sorted((y,t) for x,y,a,b,font,s,t in p if t.startswith(('[STORY','[SHARED')))
    nums=[(y,int(t)) for x,y,a,b,font,s,t in p if x>400 and t.isdigit()]
    readings=[]
    def add(j,c,title,lines):
        assert title and lines,(unit,j)
        readings.append(dict(type=c,title=title,pdf_page=j+1,lines=lines))
    for y,c in cats:
        z,n=min(nums,key=lambda item:abs(item[0]+5-y))
        assert abs(z-y)<13
        j=k+n-int(next(t for x,h,a,b,font,s,t in p if h>805 and t.isdigit()))
        q=d[j]
        title=' '.join(t for x,h,a,b,font,s,t in q if h<60 and s>=17 and x>85)
        if 'POEM' in c:
            lines=[t for h,t in sorted((h,t) for x,h,a,b,font,s,t in q if 'GrapeSEED' in font and s>=14)][1:]
        elif 'BIG' in c:
            lines=bigbook(doc[j],u,j+1)
        else:
            def order(l):
                x,h=l[:2]
                if 'DICTIONARY' in c and 2<=u<=10:return x>300,h,x
                if (u,j+1)==(4,98):return x,h
                if (u,j+1)==(14,100):return (h-100)//77,x,h
                return h,x
            lines=[t for x,h,a,b,font,s,t in sorted(q,key=order) if (x>195 or ("DICTIONARY" in c and 2<=u<=10 and x>=130)) and 75<h<815 and s>=8 and 'Century' in font and t.lower() not in ('title page','the end','13 the end')]
        if (u,j+1)==(2,106):lines=[re.sub(r'^(11|12) ', '', t) for t in lines]
        if 'DICTIONARY' in c:
            count=1 if u==11 else 2
            printed=' '.join(lines[:count])
            if title in printed or printed==title:
                title=printed
                lines=lines[count:]
        add(j,c.strip('[]'),title,lines)
    for j,q in enumerate(d):
        if j<len(d)-14:continue
        if any(t=='Basic Reader' for *_,t in q):
            titles=[t for x,h,a,b,font,s,t in q if s==16 and h<135]
            if titles:
                add(j,'BASIC READER',titles[0],[t for x,h,a,b,font,s,t in sorted(q,key=lambda l:l[1]) if font=='CenturyGothic' and s==10 and h>=290 and x<220])
        if u in (8,9,10) and j in (len(d)-4,len(d)-3):
            groups=collections.defaultdict(list)
            for x,h,a,b,font,s,t in sorted(q,key=lambda l:l[1]):
                if 'Century' in font and s>=8:groups[(h-95)//138,x>265].append(t)
            add(j,'LET’S START READING','Let’s Start Reading',['\n'.join(groups[g]) for g in sorted(groups)])
    dest=ROOT/'Extracted'/unit
    dest.mkdir(parents=True,exist_ok=True)
    (dest/'vocabulary.md').write_text(f'# {unit} · Vocabulary · PDF {v+1}\n\n'+''.join('- '+t+'\n' for t in words),encoding='utf8')
    (dest/'readings.md').write_text(''.join(f"## {r['title']}\n\n_{r['type']} · PDF {r['pdf_page']}_\n\n"+'  \n'.join(r['lines'])+'\n\n' for r in readings),encoding='utf8')
    (dest/'data.json').write_text(json.dumps(dict(unit=unit,source=f.name,vocabulary_page=v+1,vocabulary=words,readings=readings),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(unit,len(words),len(readings))
if __name__=='__main__':
    for f in sorted((ROOT/'Teacher Manuals').glob('*Teacher Manual.pdf')):
        process(f)


