"""下载公开来源快照；支持的事实与实验假设分别记录。"""
import hashlib,json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests
import pandas as pd
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'outputs/ch4_1030/sources';OUT.mkdir(parents=True,exist_ok=True)
SOURCES=[
 dict(id='guangdong_dr_rule',title='广东省市场化需求响应实施细则（试行稿）',
 url='https://guangdongsd.chnenergy.com.cn/dlyxww/zcfga/202303/ef890f0072234f24a3144329a34f8e97/files/aa4a553aa4c54c7f849c4aaf854ba491.pdf',
 fact='附录市场参数：日前邀约报价下限70元/MWh、上限3500元/MWh；虚拟电厂申报容量下限0.3MW。',
 application='历史规则边界支持低价情景与价格扫描，不声称70元/MWh为2026年实际成交价；不据此推导本算例6.6MW上限。',suffix='pdf'),
 dict(id='guangdong_dr_briefing',title='广东省市场化需求响应实施细则（试行）宣贯：广东省电力调度中心',
 url='https://guangdongsd.chnenergy.com.cn/dlyxww/zcfga/202303/ef890f0072234f24a3144329a34f8e97/files/223e4a1ef79e47e6a90be5b1fe6b4b06.pdf',
 fact='市场申报段说明：容量不低于0.3MW，单段响应价格范围70—3500元/MWh。',application='交叉核对历史市场参数；14:00—15:00按用户指定，不来自该文件。',suffix='pdf'),
 dict(id='aliyun_spot',title='阿里云：什么是抢占式实例',url='https://help.aliyun.com/zh/ecs/user-guide/what-is-a-spot-instance',
 fact='闲置库存实例价格随供需浮动，实例规格折扣最低可为按量付费原价10%；云盘和公网带宽等不在实例规格价格内。',
 application='支持闲时资源有折扣的经济背景，不能等同于任务利润；本轮保留g=5，不据此修改机会成本。',suffix='html')]
def download(s):
 row={**s,'access_date':'2026-10-30','snapshot_file':'','snapshot_sha256':'','http_status':None,'download_status':''}
 try:
  response=requests.get(s['url'],timeout=30);row['http_status']=response.status_code;response.raise_for_status()
  blob=response.content
  if s['suffix']=='pdf' and not blob.startswith(b'%PDF'):raise ValueError('响应不是PDF')
  path=OUT/(s['id']+'.'+s['suffix']);path.write_bytes(blob)
  row.update(snapshot_file=str(path.relative_to(ROOT)),snapshot_sha256=hashlib.sha256(blob).hexdigest(),download_status='saved')
 except Exception as e:row['download_status']=str(e)
 return row
with ThreadPoolExecutor(max_workers=3) as pool:rows=list(pool.map(download,SOURCES))
pd.DataFrame(rows).to_csv(OUT/'source_catalog.csv',index=False)
(OUT/'verified_source_facts.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
pd.DataFrame([
 dict(parameter='dr_price',value='70',unit='元/MWh',kind='公开历史规则下限；实验取值，非实际出清价格'),
 dict(parameter='dr_cap_each',value='6.6',unit='MW',kind='实验假设：区域2备用需求13.2MW均分至两中心'),
 dict(parameter='dr_time',value='14:00—15:00',unit='1h',kind='用户指定'),
 dict(parameter='risk_base',value='20/30/50',unit='元/(等效任务·逾期小时)',kind='既有工程基值及独立敏感性候选，非公开合同费率'),
 dict(parameter='g',value='5',unit='元/等效任务',kind='保留原经济情景，非云服务单价或实测利润'),
 dict(parameter='line_factors',value='105/100/95/90',unit='%',kind='用户确认敏感性；乘共同基准最坏潮流，非IEEE原始热稳限值')
]).to_csv(OUT/'parameter_assumptions.csv',index=False)
print(pd.DataFrame(rows)[['id','download_status']].to_string(index=False))
