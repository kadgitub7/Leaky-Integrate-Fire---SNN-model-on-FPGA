"""Small .xlsx writer: write(path, [(sheet name, rows, column widths)]). First row = header (bold, filter, frozen). Numbers stay numbers."""
import zipfile,re
from xml.sax.saxutils import escape
def col(i):
    s=''; i+=1
    while i: i,r=divmod(i-1,26); s=chr(65+r)+s
    return s
def write(p,sheets):
    X='<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'; N='http://schemas.openxmlformats.org/spreadsheetml/2006/main'; R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
    with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED) as z:
        n=len(sheets); z.writestr('[Content_Types].xml',X+'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'+''.join(f'<Override PartName="/xl/worksheets/sheet{i+1}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' for i in range(n))+'</Types>')
        z.writestr('_rels/.rels',X+f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="{R}/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        z.writestr('xl/_rels/workbook.xml.rels',X+'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+''.join(f'<Relationship Id="rId{i+1}" Type="{R}/worksheet" Target="worksheets/sheet{i+1}.xml"/>' for i in range(n))+f'<Relationship Id="rId{n+1}" Type="{R}/styles" Target="styles.xml"/></Relationships>')
        z.writestr('xl/styles.xml',X+f'<styleSheet xmlns="{N}"><fonts count="2"><font><sz val="10"/><name val="Calibri"/></font><font><b/><sz val="10"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font></fonts><fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FF1B4F8A"/></patternFill></fill></fills><borders count="2"><border/><border><bottom style="thin"><color rgb="FFDDDDDD"/></bottom></border></borders><cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="2"><xf fontId="0" fillId="0" borderId="1" applyBorder="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf><xf fontId="1" fillId="2" borderId="1" applyFont="1" applyFill="1" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf></cellXfs></styleSheet>')
        names=''; dn=''
        for i,(name,rows,w) in enumerate(sheets):
            m=len(rows[0]); L=f'{col(m-1)}{len(rows)}'; names+=f'<sheet name="{escape(name)}" sheetId="{i+1}" r:id="rId{i+1}"/>'; dn+=f'<definedName name="_xlnm._FilterDatabase" localSheetId="{i}" hidden="1">\'{escape(name)}\'!$A$1:${col(m-1)}${len(rows)}</definedName>'
            def c(r,j,v):
                s=' s="1"' if r==0 else ''; a=f'{col(j)}{r+1}'
                return f'<c r="{a}"{s}><v>{v}</v></c>' if isinstance(v,(int,float)) and not isinstance(v,bool) else f'<c r="{a}"{s} t="inlineStr"><is><t xml:space="preserve">{escape(re.sub(r"[\x00-\x08\x0b-\x1f]","",str(v)))}</t></is></c>'
            z.writestr(f'xl/worksheets/sheet{i+1}.xml',X+f'<worksheet xmlns="{N}"><sheetViews><sheetView workbookViewId="0"{" tabSelected=\"1\"" if i==0 else ""}><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews><cols>'+''.join(f'<col min="{j+1}" max="{j+1}" width="{x}" customWidth="1"/>' for j,x in enumerate(w))+'</cols><sheetData>'+''.join(f'<row r="{r+1}">'+''.join(c(r,j,v) for j,v in enumerate(q))+'</row>' for r,q in enumerate(rows))+f'</sheetData><autoFilter ref="A1:{L}"/></worksheet>')
        z.writestr('xl/workbook.xml',X+f'<workbook xmlns="{N}" xmlns:r="{R}"><sheets>{names}</sheets><definedNames>{dn}</definedNames></workbook>')
