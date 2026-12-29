"""Small LaTeX-to-Word-equation converter: enough for the formulas of this document. tex2omml(s) -> OMML string."""
import re
from xml.sax.saxutils import escape
SYM={'alpha':'α','beta':'β','gamma':'γ','delta':'δ','Delta':'Δ','epsilon':'ε','eta':'η','theta':'θ','kappa':'κ','lambda':'λ','mu':'μ','pi':'π','rho':'ρ','sigma':'σ','Sigma':'Σ','tau':'τ','phi':'φ','Phi':'Φ','omega':'ω','Omega':'Ω','cdot':'·','times':'×','approx':'≈','leq':'≤','geq':'≥','neq':'≠','ll':'≪','gg':'≫','pm':'±','to':'→','rightarrow':'→','leftarrow':'←','infty':'∞','partial':'∂','in':'∈','propto':'∝','ldots':'…','cdots':'⋯','quad':'  ','qquad':'    ',',':' ',';':' ','!':'','%':'%','{':'{','}':'}','_':'_','|':'‖','prime':'′','odot':'⊙','sim':'∼','langle':'⟨','rangle':'⟩','min':'min','max':'max'}
FUN='ln log exp tanh sinh asinh cosh sin cos tan min max argmax sign sgn clip median mean ReLU'.split()
NARY={'sum':'∑','int':'∫','prod':'∏'}
def run(t,plain=False): return f'<m:r>{"<m:rPr><m:sty m:val=\"p\"/></m:rPr>" if plain else ""}<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr><m:t xml:space="preserve">{escape(t)}</m:t></m:r>' if t else ''
def tok(s): return re.findall(r'\\[A-Za-z]+|\\.|[{}^_&]|\\\\|\s+|\d+(?:\.\d+)?|.',s)
class P:
    def __init__(s,t): s.t=[x for x in tok(t) if not x.isspace()]; s.i=0; s.raw=t
    def peek(s): return s.t[s.i] if s.i<len(s.t) else None
    def nxt(s): s.i+=1; return s.t[s.i-1]
    def group(s):       # argument: {…} or one atom
        if s.peek()=='{': s.nxt(); o=s.seq('}'); s.nxt(); return o
        return s.atom()
    def text(s):        # \text{…}: words with their blanks
        assert s.nxt()=='{'; o=[]; d=1
        while True:
            x=s.nxt()
            if x=='{': d+=1
            if x=='}':
                d-=1
                if not d: break
            o.append(x)
        return ''.join(o)
    def seq(s,end=None):
        o=[]
        while s.peek() is not None and s.peek()!=end:
            if end=='\\right' and s.peek()=='\\right': break
            o.append(s.script())
        return ''.join(o)
    def script(s):
        x=s.peek()
        if x and x[1:] in NARY and x[0]=='\\':
            s.nxt(); lo=hi=''
            while s.peek() in ('_','^'):
                if s.nxt()=='_': lo=s.group()
                else: hi=s.group()
            return f'<m:nary><m:naryPr><m:chr m:val="{NARY[x[1:]]}"/><m:limLoc m:val="undOvr"/>{"" if lo else "<m:subHide m:val=\"1\"/>"}{"" if hi else "<m:supHide m:val=\"1\"/>"}</m:naryPr><m:sub>{lo}</m:sub><m:sup>{hi}</m:sup><m:e>{s.script() if s.peek() else ""}</m:e></m:nary>'
        b=s.atom(); lo=hi=None
        while s.peek() in ('_','^'):
            if s.nxt()=='_': lo=s.group()
            else: hi=s.group()
        if lo and hi: return f'<m:sSubSup><m:e>{b}</m:e><m:sub>{lo}</m:sub><m:sup>{hi}</m:sup></m:sSubSup>'
        if lo: return f'<m:sSub><m:e>{b}</m:e><m:sub>{lo}</m:sub></m:sSub>'
        if hi: return f'<m:sSup><m:e>{b}</m:e><m:sup>{hi}</m:sup></m:sSup>'
        return b
    def atom(s):
        x=s.nxt()
        if x=='{': s.i-=1; return s.group()
        if x=='\\frac': a=s.group(); b=s.group(); return f'<m:f><m:num>{a}</m:num><m:den>{b}</m:den></m:f>'
        if x=='\\sqrt': return f'<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/><m:e>{s.group()}</m:e></m:rad>'
        if x in ('\\text','\\mathrm','\\operatorname'): return run(TXT(s),True)
        if x in ('\\mathbf','\\boldsymbol'): return s.group()
        if x in ('\\bar','\\hat','\\tilde'): return f'<m:acc><m:accPr><m:chr m:val="{dict(bar="̅",hat="̂",tilde="̃")[x[1:]]}"/></m:accPr><m:e>{s.group()}</m:e></m:acc>'
        if x=='\\left':
            a=s.nxt(); a=a[1:] if a[0]=='\\' and len(a)>1 else a; e=s.seq('\\right'); s.nxt(); b=s.nxt(); b=b[1:] if b[0]=='\\' and len(b)>1 else b
            return f'<m:d><m:dPr><m:begChr m:val="{"" if a=="." else a}"/><m:endChr m:val="{"" if b=="." else b}"/></m:dPr><m:e>{e}</m:e></m:d>'
        if x=='\\overline': return f'<m:acc><m:accPr><m:chr m:val="̅"/></m:accPr><m:e>{s.group()}</m:e></m:acc>'
        if x=='\\tfrac': a=s.group(); b=s.group(); return f'<m:f><m:num>{a}</m:num><m:den>{b}</m:den></m:f>'
        if x=='\\ ': return run(' ',True)
        if x=='\\|': return run('∥')
        if x=='\\arg': return run('arg ',True)
        if x=='\\circ': return run('°')
        if x in ('\\leftarrow',): return run('←')
        if x[0]=='\\':
            k=x[1:]
            if k in FUN: return run(k,True)
            if k in SYM: return run(SYM[k])
            raise ValueError('unknown '+x+' in '+s.raw)
        return run({'-':'−','*':'∗'}.get(x,x),x.isdigit())
def TXT(p):   # words keep their blanks: read them from the raw string
    k=sum(1 for x in p.t[:p.i-1] if x in ('\\text','\\mathrm','\\operatorname')); m=list(re.finditer(r'\\(?:text|mathrm|operatorname)\{([^{}]*)\}',p.raw))[k]; p.text(); return m[1].replace('\\_','_').replace('\\%','%')
def tex2omml(t,display=False):
    e=f'<m:oMath>{P(t).seq()}</m:oMath>'; return f'<m:oMathPara>{e}</m:oMathPara>' if display else e
