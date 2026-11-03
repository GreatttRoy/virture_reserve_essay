from xml.dom import minidom as D
from zipfile import ZipFile
from pathlib import Path
import re,copy,json
src=Path('/Users/roy/Downloads/博士开题/【1103】energies 论文_中文初稿.docx')
out=src.with_name(src.stem+'_图表公式编号修订版.docx')
with ZipFile(src) as z: files={i.filename:(i,z.read(i.filename)) for i in z.infolist()}
doc=D.parseString(files['word/document.xml'][1]);ps=list(doc.getElementsByTagName('w:p'));log=[]
def nodes(p):return [x for x in p.getElementsByTagName('*') if x.tagName in ('w:t','m:t')]
def txt(p):return ''.join(x.firstChild.data if x.firstChild else '' for x in nodes(p))
def setnode(n,s):
 while n.firstChild:n.removeChild(n.firstChild)
 n.appendChild(doc.createTextNode(s));n.setAttribute('xml:space','preserve')
def replace_span(p,start,end,new):
 ns=nodes(p);off=0; segments=[]
 for n in ns:
  s=n.firstChild.data if n.firstChild else '';segments.append((n,off,off+len(s),s));off+=len(s)
 touched=False
 for n,a,b,s in segments:
  if b<=start or a>=end:continue
  l=max(0,start-a);r=min(len(s),end-a);setnode(n,s[:l]+(new if not touched else '')+s[r:]);touched=True
 assert touched

def repl(i,old,new):
 p=ps[i];s=txt(p);assert old in s,(i,old,s);at=s.index(old);replace_span(p,at,at+len(old),new);log.append((i,old,new))
def replace_whole(i,new):
 p=ps[i];old=txt(p);replace_span(p,0,len(old),new);log.append((i,old,new))
figs=[270,479,481,638,640,642,644,651,653,655,659,665,667,671,675,677,682,684,688,693,695,697]
tables=[77,165,272,323,397,431,482,502,522,542,558,578]
for label,indices in [('图',figs),('表',tables)]:
 for k,i in enumerate(indices,1):
  s=txt(ps[i]);m=re.match(label+r'\s*\d*\s*[:：]?\s*',s);assert m,(i,s)
  replace_span(ps[i],0,m.end(),f'{label}{k} ');log.append((i,s,txt(ps[i])))
repl(268,'如表1所示','如表3所示');repl(268,'如表2所示','如表4所示');repl(268,'风电机组的参数表4所示','风电机组的参数如表5所示');repl(268,'如表5所示','如表6所示') if False else None
# last replacement must target load only
repl(268,'负荷预测值如表5所示','负荷预测值如表6所示')
repl(476,'表6和表7','表8—表11');repl(476,'如图1所示','如图2所示')
# Refer to topology, availability, and task samples where introduced.
repl(266,'构建两区域虚拟备用仿真模型。','构建两区域虚拟备用仿真模型，系统拓扑见图1。')
repl(467,'设置了两个方案，','设置了两个方案，机组可用性设置见表7。')
repl(476,'选用14时生成虚拟备用的报量报价曲线。','风险成本计算采用的随机样本如图3所示，选用14时生成虚拟备用的报量报价曲线。')
replace_whole(574,'对方案1和方案2分别进行电能量与备用联合出清，成本汇总见表12和图4，电能量与备用出清结果分别见图5和图6，Benders分解算法的收敛过程见图7。')
repl(576,'图 4(b) 和图 4(d)','图5(b)和图5(d)')
repl(577,'图 5(b) 和图 4(f)','图6(b)和图6(f)')
for i,mp in {647:{6:8},648:{7:9},649:{8:10},657:{9:11},669:{11:12,12:13},672:{13:14},678:{14:15,15:16},679:{14:15},696:{21:20},698:{22:21,23:22}}.items():
 p=ps[i];s=txt(p)
 for m in reversed(list(re.finditer(r'图\s*(\d+)',s))):
  num=int(m[1]);assert num in mp;replace_span(p,m.start(),m.end(),'图'+str(mp[num]));log.append((i,m[0],'图'+str(mp[num])))
# Append a standard right-aligned number to the previously unnumbered profit equation.
p=ps[466];pp=p.getElementsByTagName('w:pPr')[0]
tabs=doc.createElement('w:tabs')
for val,pos in [('center','4200'),('right','8958')]:
 t=doc.createElement('w:tab');t.setAttribute('w:val',val);t.setAttribute('w:pos',pos);tabs.appendChild(t)
pp.appendChild(tabs)
r=doc.createElement('w:r');r.appendChild(doc.createElement('w:tab'));p.appendChild(r)
r=doc.createElement('w:r');t=doc.createElement('w:t');t.appendChild(doc.createTextNode('(89)'));r.appendChild(t);p.appendChild(r)
for i,n in [(469,90),(470,91),(471,92),(474,93)]:
 s=txt(ps[i]);m=re.search(r'\(\d+\)\s*$',s);assert m;replace_span(ps[i],m.start(),m.end(),f'({n})')
 # Remove literal equation-alignment markers accidentally retained inside math text.
 for t in nodes(ps[i]):
  if t.firstChild and '#' in t.firstChild.data:setnode(t,t.firstChild.data.replace('#',' '))
replace_whole(473,'式（90）以需求响应收入扣除任务延期风险成本为目标，风险成本按式（29）—（31）计算。任务处理速率满足式（15），功耗按式（7）计算，任务队列及延期处理满足式（8）—（13）。负荷削减量及其上限分别由式（91）和式（92）确定，并按式（93）将任务迁移量设为零：')
# Add bookmarks for new equation numbers, preserving all original OMML.
maxid=max(int(b.getAttribute('w:id')) for b in doc.getElementsByTagName('w:bookmarkStart'))
for n,i in [(89,466),(90,469),(91,470),(92,471),(93,474)]:
 p=ps[i];maxid+=1;b=doc.createElement('w:bookmarkStart');b.setAttribute('w:id',str(maxid));b.setAttribute('w:name',f'Eq_{n:03}')
 # Bookmarks enclose the equation paragraph content, allowing future cross-references.
 anchor=next(x for x in p.childNodes if x.nodeType==x.ELEMENT_NODE and x.tagName!='w:pPr');p.insertBefore(b,anchor)
 e=doc.createElement('w:bookmarkEnd');e.setAttribute('w:id',str(maxid));p.appendChild(e)
# Normalize bibliography bookmark names and existing REF fields together.
bibmap={}
for p in ps:
 m=re.match(r'\[(\d+)\]',txt(p))
 if m:
  for b in p.getElementsByTagName('w:bookmarkStart'):
   name=b.getAttribute('w:name')
   if name.startswith('Bib_'):bibmap[name]=f'Bib_{int(m[1]):03}'
for b in doc.getElementsByTagName('w:bookmarkStart'):
 name=b.getAttribute('w:name')
 if name in bibmap:b.setAttribute('w:name',bibmap[name])
for f in doc.getElementsByTagName('w:instrText'):
 if f.firstChild:
  s=f.firstChild.data;f.firstChild.data=re.sub(r'Bib_\d+',lambda m:bibmap.get(m[0],m[0]),s)
# Ensure every REF target exists.
names={b.getAttribute('w:name') for b in doc.getElementsByTagName('w:bookmarkStart')}
for f in doc.getElementsByTagName('w:instrText'):
 m=re.search(r'\bREF\s+(\S+)',f.firstChild.data if f.firstChild else '')
 if m:assert m[1] in names,m[1]
with ZipFile(out,'w') as z:
 for name,(info,data) in files.items():z.writestr(info,doc.toxml(encoding='UTF-8') if name=='word/document.xml' else data)
Path('tmp/docx_numbering/change_log.json').write_text(json.dumps(log,ensure_ascii=False,indent=2))
print(out);print('Figures',len(figs),'Tables',len(tables),'Equations',93,'Edits',len(log))
