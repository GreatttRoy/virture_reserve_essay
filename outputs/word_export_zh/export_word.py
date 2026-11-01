from pathlib import Path
import re, subprocess, json, copy
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
root=Path('/Users/roy/virture_reserve_essay')
work=root/'outputs/word_export_zh'
src=root/'MDPI_template_ACS_en/manuscript_revised_zh.md'
s=src.read_text(); body,refs=s.split('# 参考文献',1)
# Keep original prose and attach cross-reference numbers to author-year citations.
body=re.sub(r'\[([^\]]+)\]\(#ref-[^)]+\)',r'\1',body)
map_simple={'Holttinen':1,'Lechl':2,'Gulotta':3,'Aikema':4,'Fu':6,'Coskun':7,'Senga':8,'Lindberg':10,'Zhu':11,'Hogade':12,'Ruiz Duarte 和 Fan':14,'Han':16,'Wan':17,'Dvorkin':18,'Tsiligkaridis':19,'Zeng':20,'Ruan':21,'Zhang':22,'Acun':23,'Liu':24,'Wu':32,'Sun':27,'Brenner':46,'Mei':29,'Ju 和 Zhang':41,'蔡帜':43,'Laporte 与 Louveaux':44,'Noyan':45}
pat=r'(Ruiz Duarte 和 Fan|Ju 和 Zhang|Laporte 与 Louveaux|Aumann 和 Shapley|[A-Za-z]+|蔡帜)\s*(等)?\s*(?:（(\d{4})）|，(\d{4}))'
lines=[]; author_refs=[]
for line in body.splitlines():
 def author(m):
  name=m[1]; year=m[3] or m[4]; n=map_simple.get(name)
  if name=='Wang': n={'2019':5,'2024':25}.get(year,30 if '多能源虚拟电厂' in line else 13)
  if name=='Yang': n=28 if '日前竞价' in line else 9
  if name=='Li': n=31 if '鲁棒报价' in line else 15
  if name=='Zhang' and year=='2021': n=39
  if name=='Wu' and year=='2026': n=26
  if name=='Aumann 和 Shapley': n=40
  if n is None: return m[0]
  author_refs.append((m[0],n))
  return m[0]+f'@@CITE{n}@@'
 lines.append(re.sub(pat,author,line))
body='\n'.join(lines)
# Existing numeric citations, excluding math intervals and equation syntax.
body=re.sub(r'\[(\d{1,2}(?:\s*[,，]\s*\d{1,2})*)\]',lambda m: '['+','.join(f'@@REF{int(n)}@@' for n in re.split('[,，]',m[1]))+']',body)
body=re.sub(r'@@CITE(\d+)@@',r'[@@REF\1@@]',body)
refs=re.sub(r'<a id="[^"]+"></a>\s*','',refs)
refs=re.sub(r'^\[(\d+)\]',r'[@@BIB\1@@]',refs,flags=re.M)
s=body+'\n\n# 参考文献\n'+refs
def prose_constraints(m):
 text=m[1]
 num=re.search(r'\\tag\{(101|102)\}',text)
 if not num:return m[0]
 text=re.sub(r'\\tag\{[^}]+\}','',text).replace(r'\begin{aligned}','').replace(r'\end{aligned}','')
 chunks=[];mathrows=[]
 def flush():
  if mathrows:
   chunks.append('$$\n'+r'\begin{gathered}'+'\n'+r'\\'.join(mathrows)+'\n'+r'\end{gathered}'+'\n$$');mathrows.clear()
 for row in text.split('\\\\'):
  row=row.strip().replace('&',' ')
  if not row:continue
  if r'\min' in row and r'\text{' in row and re.search('[\u4e00-\u9fff]',row):
   note=re.search(r'\\text\{([^{}]*)\}',row)
   mathrows.append(re.sub(r'\\text\{[^{}]*\}','',row));flush();chunks.append(note[1]);continue
  if r'\text{' in row and re.search('[\u4e00-\u9fff]',row) and r'\min' not in row:
   flush()
   row=re.sub(r'\\text\{([^{}]*)\}',r'\1',row).replace(r'\mathrm{s.t.}', 's.t.').replace(r'\quad',' ')
   chunks.append(row.strip())
  else:mathrows.append(row)
 flush();chunks.append('EQNUM'+num[1]);return '\n\n'.join(chunks)
s=re.sub(r'\$\$(.*?)\$\$',prose_constraints,s,flags=re.S)
# Make equation labels portable to native Office Math.
s=re.sub(r'\\tag\{([^}]+)\}',r'\\qquad\\text{(\1)}',s)
def portable_math(m):
 text=m[1]
 text=re.sub(r'(?<!\\)\\ ', ' ', text)
 if r'\text{(96)}' in text:
  text=text.replace(r'&\le v_',r'\\ &\le v_')
 if r'\begin{aligned}' in text:
  text=text.replace('&',' ')
 def wrap_text(t):
  v=t[1]
  if len(v)>28 and re.search('[\u4e00-\u9fff]',v):
   return r'\\'.join(r'\text{'+v[i:i+24]+'}' for i in range(0,len(v),24))
  return t[0]
 text=re.sub(r'\\text\{([^{}]+)\}',wrap_text,text)
 label=re.search(r'\\qquad\\text\{\((96|101|102)\)\}',text)
 if label:
  text=text[:label.start()]+text[label.end():]
 return '$$'+text+'$$'+ ('\n\nEQNUM'+label[1] if label else '')
s=re.sub(r'\$\$(.*?)\$\$',portable_math,s,flags=re.S)
# A source symbol row sits outside its Markdown table; join it back.
s=s.replace('\n\n| $\\beta_{\\mathrm{IDC}', '\n| $\\beta_{\\mathrm{IDC}')
# Repair the single isolated Markdown table row while retaining its content.
(work/'prepared.md').write_text(s)
for img in re.findall(r'!\[[^\]]*\]\(([^)]+)\)',s):
 assert (src.parent/img).exists(), img
subprocess.run(['/usr/local/bin/pandoc',str(work/'prepared.md'),'-f','markdown+tex_math_dollars','-t','docx','--resource-path',str(src.parent),'-o',str(work/'base.docx')],check=True)
doc=Document(work/'base.docx')
sec=doc.sections[0]; sec.page_width=Cm(21);sec.page_height=Cm(29.7)
sec.top_margin=Cm(2);sec.bottom_margin=Cm(2);sec.left_margin=Cm(1.8);sec.right_margin=Cm(1.8)
for st in doc.styles:
 if st.type==1 or st.type==2:
  st.font.name='Times New Roman';st.font.size=Pt(11);st.font.color.rgb=RGBColor(0,0,0)
  rp=st.element.get_or_add_rPr(); rf=rp.find(qn('w:rFonts'))
  if rf is None: rf=OxmlElement('w:rFonts');rp.insert(0,rf)
  rf.set(qn('w:eastAsia'),'Songti SC')
normal=doc.styles['Normal']; normal.paragraph_format.line_spacing=1.2;normal.paragraph_format.space_after=Pt(5)
for name,sz in [('Equation',9.5),('Equation Compact',7),('Equation Text',8.5)]:
 st=doc.styles.add_style(name,1);st.base_style=normal;st.font.name='Times New Roman';st.font.size=Pt(sz)
for name,size in [('Title',18),('Heading 1',15),('Heading 2',13),('Heading 3',11.5)]:
 st=doc.styles[name];st.font.size=Pt(size);st.font.bold=True
 st.paragraph_format.space_before=Pt(12);st.paragraph_format.space_after=Pt(6)
 st.paragraph_format.keep_with_next=True
for idx,p in enumerate(doc.paragraphs):
 if idx==0:
  p.style='Title';p.alignment=WD_ALIGN_PARAGRAPH.CENTER
  p.text=p.text.replace('（修订稿中文版）','\n（修订稿中文版）')
 elif p.style.name.startswith('Heading'):
  level=int(p.style.name[-1]);p.style=f'Heading {min(level,3)}'
 if p.text=='参考文献' or p.text=='符号、参数、集合与缩写':p.paragraph_format.page_break_before=True
 if re.fullmatch(r'EQNUM(96|101|102)',p.text):
  if idx>0:doc.paragraphs[idx-1].paragraph_format.keep_with_next=True
  p.text='('+p.text[5:]+')'
  p.alignment=WD_ALIGN_PARAGRAPH.RIGHT;p.paragraph_format.space_before=Pt(0);p.paragraph_format.space_after=Pt(4)
 if p._p.xpath('.//m:oMathPara'):
  mt=''.join(p._p.xpath('.//m:t/text()'))
  p.style='Equation Compact' if '(96)' in mt else ('Equation Text' if '(101)' in mt or '(102)' in mt else 'Equation')
  rp=OxmlElement('w:rPr');sz=OxmlElement('w:sz');sz.set(qn('w:val'),'14' if '(96)' in mt else ('17' if '(101)' in mt or '(102)' in mt else '19'));rp.append(sz);p._p.get_or_add_pPr().append(rp)
  p.paragraph_format.space_before=Pt(4);p.paragraph_format.space_after=Pt(5)
  p.paragraph_format.keep_together=True
  for e in p._p.xpath('.//m:r'):
   rp=e.find(qn('w:rPr'))
   if rp is None: rp=OxmlElement('w:rPr');e.insert(0,rp)
   sz=OxmlElement('w:sz');sz.set(qn('w:val'),'14' if '(96)' in ''.join(p._p.xpath('.//m:t/text()')) else '19');rp.append(sz)
# Resize images within text width and cap height to avoid oversized figure pages.
for shape in doc.inline_shapes:
 factor=min(Cm(17.3)/shape.width,Cm(15.8)/shape.height,1)
 shape.width=int(shape.width*factor);shape.height=int(shape.height*factor)
for p in doc.paragraphs:
 if p._p.xpath('.//w:drawing'):
  p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.keep_with_next=True
 if p.style.name in ('Image Caption','Caption'):
  p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.keep_with_next=False
  p.paragraph_format.space_after=Pt(8)
for table in doc.tables:
 table.alignment=WD_TABLE_ALIGNMENT.CENTER;table.autofit=False
 cols=len(table.columns); widths=([6.3,9.4,1.7] if cols==3 else [17.4/cols]*cols)
 if cols==3 and table.rows[0].cells[0].text=='符号':widths=[8,7.5,1.9]
 if cols==3 and any('准入项目' in c.text for c in table.rows[0].cells):widths=[2.2,7.6,7.6]
 for c,w in zip(table.columns,widths):c.width=Cm(w)
 for ri,row in enumerate(table.rows):
  pr=row._tr.get_or_add_trPr()
  cant=OxmlElement('w:cantSplit');pr.append(cant)
  if ri==0:pr.append(OxmlElement('w:tblHeader'))
  for ci,cell in enumerate(row.cells):
   cell.width=Cm(widths[ci]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   tcpr=cell._tc.get_or_add_tcPr(); borders=OxmlElement('w:tcBorders')
   for side in ('top','left','bottom','right'):
    e=OxmlElement('w:'+side);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'D9D9D9');borders.append(e)
   tcpr.append(borders)
   mar=OxmlElement('w:tcMar')
   for side in ('top','left','bottom','right'):
    e=OxmlElement('w:'+side);e.set(qn('w:w'),'75');e.set(qn('w:type'),'dxa');mar.append(e)
   tcpr.append(mar)
   if ri==0:
    sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'EAEAEA');tcpr.append(sh)
   for p in cell.paragraphs:
    p.paragraph_format.space_after=Pt(2);p.paragraph_format.space_before=Pt(2);p.paragraph_format.line_spacing=1.05
    for r in p.runs:r.font.size=Pt(9)
    for mr in p._p.xpath('.//m:r'):
     rp=mr.find(qn('w:rPr'))
     if rp is None:rp=OxmlElement('w:rPr');mr.insert(0,rp)
     sz=OxmlElement('w:sz');sz.set(qn('w:val'),'16');rp.append(sz)
# OOXML fields with cached results: dynamic bibliography numbers and clickable REF fields.
def runtext(text, prop=None):
 r=OxmlElement('w:r')
 if prop is not None:r.append(copy.deepcopy(prop))
 t=OxmlElement('w:t');t.set(qn('xml:space'),'preserve');t.text=text;r.append(t);return r
def field(code,cache,prop):
 arr=[]
 for kind,text in [('begin',None),('instr',code),('separate',None),('text',cache),('end',None)]:
  if kind=='text':arr.append(runtext(text,prop));continue
  r=OxmlElement('w:r')
  if prop is not None:r.append(copy.deepcopy(prop))
  if kind=='instr':e=OxmlElement('w:instrText');e.set(qn('xml:space'),'preserve');e.text=' '+text+' '
  else:e=OxmlElement('w:fldChar');e.set(qn('w:fldCharType'),kind)
  r.append(e);arr.append(r)
 return arr
counts={'REF':0,'BIB':0}
for r in list(doc.element.xpath('.//w:r')):
 ts=r.xpath('./w:t');text=''.join(t.text or '' for t in ts)
 if not re.search(r'@@(?:REF|BIB)\d+@@',text):continue
 prop=r.find(qn('w:rPr'));parent=r.getparent();pos=parent.index(r);out=[];last=0
 for m in re.finditer(r'@@(REF|BIB)(\d+)@@',text):
  if m.start()>last:out.append(runtext(text[last:m.start()],prop))
  kind,n=m[1],int(m[2]);counts[kind]+=1
  if kind=='BIB':
   b=OxmlElement('w:bookmarkStart');b.set(qn('w:id'),str(1000+n));b.set(qn('w:name'),f'Bib_{n:03d}');out.append(b)
   out+=field('SEQ Reference \\* ARABIC',str(n),prop)
   e=OxmlElement('w:bookmarkEnd');e.set(qn('w:id'),str(1000+n));out.append(e)
  else:out+=field(f'REF Bib_{n:03d} \\h',str(n),prop)
  last=m.end()
 if last<len(text):out.append(runtext(text[last:],prop))
 for e in out:parent.insert(pos,e);pos+=1
 parent.remove(r)
# References hang at the left margin and remain readable across pages.
refsection=False
for p in doc.paragraphs:
 if p.text=='参考文献':refsection=True;continue
 if refsection:
  p.paragraph_format.left_indent=Cm(.9);p.paragraph_format.first_line_indent=Cm(-.9)
  p.paragraph_format.space_after=Pt(7);p.paragraph_format.keep_together=True
  for r in p.runs:r.font.size=Pt(10)
# Page number.
p=sec.footer.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.CENTER
for e in field('PAGE','1',None):p._p.append(e)
doc.core_properties.title=src.read_text().splitlines()[0][2:]
doc.core_properties.subject='完整中文稿及参考文献；正文引文为 Word REF 交叉引用'
out=root/'MDPI_template_ACS_en/manuscript_revised_zh.docx';doc.save(out)
assert counts['BIB']==56
report={'output':str(out),'fields':counts,'figures':len(doc.inline_shapes),'tables':len(doc.tables),'author_year_mappings':author_refs}
(work/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False))
