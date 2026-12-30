"""Markdown chapters -> Word -> PDF.   python build.py OUT.docx "Title" "Subtitle" src/a.md src/b.md ...  [--pdf]
Dialect: # part, ## chapter, ### section, #### subsection; tables; - and 1. lists; ``` code; $inline$ and $$display$$ equations; ![caption](file){w=6.3}; > note.
Figures, tables and equations are numbered per document in the order they appear."""
import time
import sys,re,os,subprocess; sys.stdout.reconfigure(encoding='utf-8'); H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from docx import Document; from docx.shared import Pt,Inches,RGBColor,Emu; from docx.enum.text import WD_ALIGN_PARAGRAPH as AL,WD_BREAK; from docx.enum.text import WD_TAB_ALIGNMENT,WD_TAB_LEADER; from docx.enum.table import WD_TABLE_ALIGNMENT; from docx.oxml.ns import qn,nsdecls; from docx.oxml import parse_xml,OxmlElement
from omml import tex2omml; from PIL import Image,ImageFont; FB,FM=ImageFont.truetype('calibrib.ttf',100),ImageFont.truetype('consola.ttf',88)
M='xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" '+nsdecls('w'); INK=RGBColor(0x19,0x19,0x19); BLUE=RGBColor(0x1b,0x4f,0x8a); W=6.5
def omml(t,d=False):
    x=tex2omml(t,d); return parse_xml(re.sub(r'^<(m:\w+)>',rf'<\1 {M}>',x,count=1))
class B:
    def __init__(s,title,sub,base):
        s.base=base; d=s.d=Document(); sec=d.sections[0]; sec.page_width,sec.page_height=Inches(8.5),Inches(11); sec.left_margin=sec.right_margin=Inches(1); sec.top_margin=Inches(.95); sec.bottom_margin=Inches(.9); s.nf=s.nt=0; s.err=[]; s.part=0
        st=d.styles; n=st['Normal']; n.font.name='Calibri'; n.font.size=Pt(11); n.font.color.rgb=INK; n.paragraph_format.space_after=Pt(7); n.paragraph_format.line_spacing=1.1; n.element.rPr.rFonts.set(qn('w:eastAsia'),'Calibri')
        for k,z,b,a in ((1,24,0,14),(2,18,22,8),(3,13.5,16,5),(4,11.5,11,3)):
            q=st[f'Heading {k}']; q.font.name='Calibri'; q.font.size=Pt(z); q.font.bold=True; q.font.color.rgb=BLUE if k<4 else INK; q.paragraph_format.space_before=Pt(b); q.paragraph_format.space_after=Pt(a); q.paragraph_format.keep_with_next=True; f=q.element.rPr.rFonts
            for w in ('w:asciiTheme','w:hAnsiTheme','w:eastAsiaTheme','w:cstheme'): f.attrib.pop(qn(w),None)
            f.set(qn('w:hAnsi'),'Calibri')
        q=st['Caption']; q.font.name='Calibri'; q.font.size=Pt(9.5); q.font.bold=False; q.font.italic=False; q.font.color.rgb=RGBColor(0x44,0x44,0x44); q.paragraph_format.space_after=Pt(10)
        for w in ('List Bullet','List Number'): st[w].paragraph_format.space_after=Pt(3)
        p=sec.header.paragraphs[0]; r=p.add_run(title); r.font.size=Pt(8.5); r.font.color.rgb=RGBColor(0x66,0x66,0x66); p=sec.footer.paragraphs[0]; p.alignment=AL.CENTER; s.field(p,'PAGE',8.5); sec.different_first_page_header_footer=True
        for _ in range(7): d.add_paragraph()
        p=d.add_paragraph(); r=p.add_run(title); r.font.size=Pt(30); r.bold=True; r.font.color.rgb=BLUE; p.paragraph_format.line_spacing=1.0
        for i,t in enumerate(sub.split('|')): p=d.add_paragraph(); r=p.add_run(t); r.font.size=Pt(14 if not i else 11); r.font.color.rgb=RGBColor(0x44,0x44,0x44)
        s.brk(); p=d.add_paragraph(); r=p.add_run('Contents'); r.bold=True; r.font.size=Pt(18); r.font.color.rgb=BLUE; s.field(d.add_paragraph(),'TOC \\o "1-3" \\h \\z \\u',11); s.first=True
    def field(s,p,code,size):
        for t,v in (('begin',None),(None,code),('separate',None),('x','…'),('end',None)):
            r=p.add_run(); r.font.size=Pt(size)
            if t in ('begin','separate','end'): e=OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'),t); r._r.append(e)
            elif t=='x': r.text=v
            else: e=OxmlElement('w:instrText'); e.set(qn('xml:space'),'preserve'); e.text=v; r._r.append(e)
    def brk(s): s.d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    def inline(s,p,t,size=None,bold=False,ital=False):
        for m in re.finditer(r'`([^`]+)`|\$([^$\n]+)\$|\*\*(.+?)\*\*|\*((?:`[^`]+`|[^*\s`])(?:`[^`]+`|[^*`])*)\*|\[([^\]]+)\]\((https?://[^)\s]+)\)|\\([$*`|_])|([^`$*\[\\]+|.)',t):
            c,q,b,i,lt,lu,es,x=m.groups()
            if c: r=p.add_run(c); r.font.name='Consolas'; r._r.rPr.rFonts.set(qn('w:hAnsi'),'Consolas'); r.font.size=Pt((size or 11)-1.5); r.bold=bold or None
            elif q:
                try: p._p.append(omml(q))
                except Exception as e: s.err.append(f'eq {q!r}: {e}'); p.add_run(q)
            elif b: s.inline(p,b,size,True,ital)
            elif i: s.inline(p,i,size,bold,True)
            elif lt:
                rid=p.part.relate_to(lu,'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',is_external=True); h=OxmlElement('w:hyperlink'); h.set(qn('r:id'),rid); r=p.add_run(lt); r.font.color.rgb=RGBColor(0x1b,0x5f,0xb8); r.underline=True; r.font.size=Pt(size) if size else None; h.append(r._r); p._p.append(h)
            else: r=p.add_run(es or x); r.bold=bold or None; r.italic=ital or None; r.font.size=Pt(size) if size else None
        return p
    def shade(s,e,c): e.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{c}"/>'))
    def table(s,rows,al,cap):
        n=len(rows[0]); bad=[r for r in rows if len(r)!=n]
        if bad: s.err.append(f'table columns {n}: {bad[0]}'); rows=[(r+['']*n)[:n] for r in rows]
        plain=lambda t:re.sub(r'\[([^\]]+)\]\([^)]*\)',r'\1',t).replace('`','').replace('*','')
        L=[min(60,max(max(len(plain(r[j])) for r in rows)**.72*1.6,max((len(w) for r in rows for w in re.split(r'[\s/]',plain(r[j]))),default=1)*1.25,5)) for j in range(n)]; size=9.5 if n<=5 else 8.5 if n<=8 else 7.5
        mono=lambda t:sum(FM.getlength(q[1:-1]) if q.startswith('`') else FB.getlength(q.replace('*','')) for q in re.findall(r'`[^`]+`|[^`]+',t))*size/100/72
        need=[max((mono(('`'+w+'`') if r[j].startswith('`') and r[j].count('`')==2 and not w.startswith('`') else w) for r in rows for w in re.split(r'(?<=[\-–])|\s|<br>',r[j]) if w and '$' not in w),default=.2)+.13 for j in range(n)]; need=[min(x,2.3) for x in need]
        ws=[W*x/sum(L) for x in L]
        if sum(need)<W:
            for _ in range(6): lo=[j for j in range(n) if ws[j]<=need[j]]; rest=W-sum(need[j] for j in lo); fr=sum(L[j] for j in range(n) if j not in lo) or 1; ws=[need[j] if j in lo else rest*L[j]/fr for j in range(n)]
        else: ws=[W*x/sum(need) for x in need]
        if cap: s.nt+=1; p=s.d.add_paragraph(style='Caption'); r=p.add_run(f'Table {s.nt}. '); r.bold=True; s.inline(p,cap,9.5); p.paragraph_format.keep_with_next=True; p.paragraph_format.space_after=Pt(3); p.paragraph_format.space_before=Pt(6)
        t=s.d.add_table(len(rows),n); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.autofit=False; pr=t._tbl.tblPr
        pr.append(parse_xml(f'<w:tblBorders {nsdecls("w")}><w:top w:val="single" w:sz="8" w:color="444444"/><w:bottom w:val="single" w:sz="8" w:color="444444"/><w:insideH w:val="single" w:sz="4" w:color="D5D5D5"/></w:tblBorders>')); pr.append(parse_xml(f'<w:tblCellMar {nsdecls("w")}><w:top w:w="35" w:type="dxa"/><w:left w:w="70" w:type="dxa"/><w:bottom w:w="35" w:type="dxa"/><w:right w:w="70" w:type="dxa"/></w:tblCellMar>'))
        for j,g in enumerate(t._tbl.tblGrid.findall(qn('w:gridCol'))): g.set(qn('w:w'),str(int(ws[j]*1440)))
        for i,r in enumerate(rows):
            tr=t.rows[i]; trp=tr._tr.get_or_add_trPr(); trp.append(OxmlElement('w:cantSplit'))
            if i==0: trp.append(OxmlElement('w:tblHeader'))
            for j,x in enumerate(r):
                c=tr.cells[j]; c.width=Inches(ws[j]); p=c.paragraphs[0]; p.paragraph_format.keep_with_next=i<min(3,len(rows)-1) or i==len(rows)-2 and len(rows)>4; p.paragraph_format.space_after=Pt(0); p.paragraph_format.line_spacing=1.0; p.alignment={'r':AL.RIGHT,'c':AL.CENTER}.get(al[j],AL.LEFT)
                parts=x.split('<br>')
                for k,y in enumerate(parts):
                    if k: p=c.add_paragraph(); p.paragraph_format.space_after=Pt(0); p.paragraph_format.line_spacing=1.0
                    s.inline(p,y,size,i==0)
                if i==0: s.shade(c._tc.get_or_add_tcPr(),'E8EEF6')
        p=s.d.add_paragraph(); p.paragraph_format.space_after=Pt(4); p.paragraph_format.line_spacing=.7
    def code(s,L):
        for i in range(0,len(L),1):
            p=s.d.add_paragraph(); r=p.add_run(L[i] or ' '); r.font.name='Consolas'; r._r.rPr.rFonts.set(qn('w:hAnsi'),'Consolas'); mx=max(map(len,L)); r.font.size=Pt(8.5 if mx<=92 else 7 if mx<=112 else 6); f=p.paragraph_format; f.space_after=Pt(0); f.line_spacing=1.0; s.shade(p._p.get_or_add_pPr(),'F4F4F2'); f.keep_with_next=i<min(len(L)-1,30)
        p.paragraph_format.space_after=Pt(9)
    def fig(s,cap,path,w):
        f=os.path.normpath(os.path.join(s.base,path))
        if not os.path.exists(f): s.err.append('missing figure '+f); s.d.add_paragraph(f'[missing figure {path}]'); return
        a,b=Image.open(f).size; w=min(w,W,8.0*a/b); p=s.d.add_paragraph(); p.alignment=AL.CENTER; p.add_run().add_picture(f,width=Inches(w)); p.paragraph_format.keep_with_next=True; p.paragraph_format.space_after=Pt(3); p.paragraph_format.line_spacing=1.0
        p._p.xpath('.//wp:docPr')[0].set('descr',re.sub(r'[*`$]','',cap)[:250]); s.nf+=1; p=s.d.add_paragraph(style='Caption'); r=p.add_run(f'Figure {s.nf}. '); r.bold=True; s.inline(p,cap,9.5)
    def md(s,text):
        L=text.replace('\r','').split('\n'); i=0; cap=None
        def flush(buf):
            if buf: s.inline(s.d.add_paragraph(),' '.join(buf)); buf.clear()
        buf=[]; num=0
        while i<len(L):
            l=L[i]; z=l.strip()
            if z.startswith('```'):
                flush(buf); k=i+1
                while not L[k].strip().startswith('```'): k+=1
                s.code(L[i+1:k]); i=k+1; continue
            if not z: flush(buf); i+=1; continue
            m=re.match(r'(#{1,4}) (.*)',z)
            if m:
                flush(buf); k=len(m[1])
                h=s.d.add_heading('',k); h.paragraph_format.page_break_before=k<=2 and not s.after1 and not re.match(r'Appendix [D-FI-M]|\d+\. |References',m[2]); s.inline(h,m[2]); [setattr(r.font,'size',None) for r in h.runs]; s.after1=k==1; i+=1; num=0; continue
            s.after1=False
            if z.startswith('$$'):
                flush(buf); t=z[2:]
                while not t.rstrip().endswith('$$'): i+=1; t+=' '+L[i].strip()
                p=s.d.add_paragraph()
                try: p._p.append(omml(t.rstrip()[:-2].strip(),True))
                except Exception as e: s.err.append(f'eq {t!r}: {e}'); p.add_run(t)
                i+=1; continue
            m=re.match(r'!\[(.*)\]\(([^)]+)\)(?:\{w=([\d.]+)\})?$',z)
            if m: flush(buf); s.fig(m[1],m[2],float(m[3] or W)); i+=1; continue
            m=re.match(r'^Table: (.*)',z)
            if m: flush(buf); cap=m[1]; i+=1; continue
            if z.startswith('|') and i+1<len(L) and re.match(r'^\|[\s:|-]+\|$',L[i+1].strip()):
                flush(buf); sp=lambda q:[x.strip().replace('\x01','|') for x in q.strip()[1:-1].replace('\\|','\x01').split('|')]; al=['r' if a.endswith(':') and not a.startswith(':') else 'c' if a.endswith(':') else 'l' for a in sp(L[i+1])]; R=[sp(z)]; i+=2
                while i<len(L) and L[i].strip().startswith('|'): R.append(sp(L[i])); i+=1
                s.table(R,al,cap); cap=None; continue
            m=re.match(r'^(\s*)(-|\d+\.) (.*)',l)
            if m:
                flush(buf); t=m[3]
                while i+1<len(L) and L[i+1].startswith('  ') and not re.match(r'^\s*(-|\d+\.) ',L[i+1]) and L[i+1].strip(): i+=1; t+=' '+L[i].strip()
                if m[2]=='-': p=s.d.add_paragraph(style='List Bullet 2' if len(m[1])>=2 else 'List Bullet'); s.inline(p,t)
                else: p=s.d.add_paragraph(); f=p.paragraph_format; f.left_indent=Inches(.3); f.first_line_indent=Inches(-.3); f.space_after=Pt(3); f.tab_stops.add_tab_stop(Inches(.3)); p.add_run(m[2]+'\t'); s.inline(p,t)
                i+=1; continue
            if z.startswith('>'):
                flush(buf); t=[]
                while i<len(L) and L[i].strip().startswith('>'): t.append(L[i].strip()[1:].strip()); i+=1
                p=s.d.add_paragraph(); s.inline(p,' '.join(t),10.5); s.shade(p._p.get_or_add_pPr(),'EEF4FB'); p.paragraph_format.left_indent=Inches(.12); p.paragraph_format.right_indent=Inches(.12); continue
            buf.append(z); i+=1
        flush(buf)
    after1=False
def pdf(*F):      # one file after the other, each in its own hidden Word; a Word that hangs is stopped (only the one started here) and the file tried again
    import tempfile
    import shutil; W_=os.path.join(tempfile.gettempdir(),f'build_word_{os.getpid()}'); os.makedirs(W_,exist_ok=True)      # Word works on a local copy: saving inside a OneDrive folder failed at times
    for f0 in F:
        f=os.path.join(W_,os.path.basename(f0)); shutil.copy2(f0,f)
        for k in range(3):
            pid=os.path.join(tempfile.gettempdir(),f'build_word_{os.getpid()}.txt'); os.path.exists(pid) and os.remove(pid)
            ps=f"""$o=@(Get-Process winword -ErrorAction SilentlyContinue | % Id); $w=New-Object -ComObject Word.Application; @(Get-Process winword | % Id | ? {{ $o -notcontains $_ }}) -join ' ' | Out-File -Encoding ascii "{pid}"; $w.Visible=$false; $w.DisplayAlerts=0
try {{ $d=$w.Documents.Open("{f}",$false,$false,$false); foreach($i in 20,21,22){{$q=$d.Styles.Item(-$i).ParagraphFormat; $q.SpaceAfter=1.5; $q.SpaceBefore=0; $q.LineSpacingRule=0}}; foreach($t in $d.TablesOfContents){{$t.Update()}}; $d.Repaginate(); foreach($t in $d.TablesOfContents){{$t.UpdatePageNumbers()}}; $d.Save(); $d.ExportAsFixedFormat("{f[:-5]}.pdf",17,$false,0,0,1,1,0,$true,$true,1); "{os.path.basename(f)} pages "+$d.ComputeStatistics(2); $d.Close($false) }} finally {{ $w.Quit() }}"""
            try: r=subprocess.run(['powershell','-NoProfile','-Command',ps],capture_output=True,text=True,timeout=420); print(r.stdout.strip(),r.stderr.strip()[:400],flush=True)
            except subprocess.TimeoutExpired:
                w=open(pid).read().split() if os.path.exists(pid) else []; [subprocess.run(['taskkill','/F','/PID',x],capture_output=True) for x in w]; print(os.path.basename(f),'Word hung, stopped',w,'trying again',flush=True); continue
            if not r.stderr.strip():
                for e in ('.docx','.pdf'):
                    for w_ in range(12):      # the target may be open for a moment (OneDrive, a viewer)
                        try: shutil.copy2(f[:-5]+e,f0[:-5]+e); break
                        except OSError as x: err=x; time.sleep(10)
                    else: print(os.path.basename(f0)[:-5]+e,'is open elsewhere, old file stays:',err,flush=True)
                break
        else: print(os.path.basename(f0),'NOT converted, the old PDF stays',flush=True)
if __name__=='__main__' and sys.argv[1]=='pdf': pdf(*map(os.path.abspath,sys.argv[2:]))
elif __name__=='__main__':
    a=[x for x in sys.argv[1:] if x!='--pdf']; out=os.path.abspath(a[0]); b=B(a[1],a[2],os.path.abspath(os.path.dirname(a[3])))
    for f in a[3:]: b.md(open(f,encoding='utf-8').read())
    b.d.core_properties.title=a[1]; b.d.core_properties.author=''; b.d.save(out); print(out,'figures',b.nf,'tables',b.nt,*b.err,sep='\n' if b.err else ' ')
    if '--pdf' in sys.argv: pdf(out)
