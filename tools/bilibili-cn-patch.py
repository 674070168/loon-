import re,sys,datetime
try:
    from zoneinfo import ZoneInfo
    NOW=datetime.datetime.now(ZoneInfo('Asia/Shanghai'))
except Exception:
    NOW=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8)))
src=open(sys.argv[1],encoding='utf-8').read()
src=src.replace('optimizeCdn=switch,false,tag=优化CDN','btr=switch,true,tag=BTR多线程下载')
src=re.sub(r'cdnHost=select,.*\n','',src)
src=src.replace(', ${cdnHost}','')
# feed/homepage: CDN optimize off (breaks homepage loading), playurl only
src='\n'.join(l for l in src.split('\n') if 'bilibili.cdn' not in l)
src=src.replace(', ${optimizeCdn}','').replace('${optimizeCdn}, ','')
rules="""DOMAIN-SUFFIX,mcdn.bilivideo.cn,REJECT
DOMAIN-SUFFIX,mcdn.bilivideo.com,REJECT
DOMAIN-SUFFIX,szbdyd.com,REJECT
DOMAIN-SUFFIX,mountaintoys.cn,REJECT
DOMAIN-KEYWORD,pcdn,REJECT
"""
if 'mcdn.bilivideo.cn,REJECT' not in src:
    src=src.replace('DEST-PORT,9102,REJECT-NO-DROP\n','DEST-PORT,9102,REJECT-NO-DROP\n'+rules)
src=re.sub(r'#!date=.*','#!date='+NOW.strftime('%Y-%m-%d %H:%M'),src)
btr_line='request if ${url} ~= /^https:\\/\\/[^/]+\\.bilivideo\\.com\\/upgcxcode\\// then script("https://raw.githubusercontent.com/674070168/loon-/main/scripts/bili-btr-loon.js") with timeout=30, enable=${btr}, tag="bilibili.btr"\n'
src=src.replace('[MitM]', btr_line+'\n[MitM]')
src=src.replace('hostname = ', 'hostname = *.bilivideo.com, ')
src=re.sub(r'#!name=.*','#!name=哔哩哔哩增强（国内CDN版）（更新 '+NOW.strftime('%Y-%m-%d %H:%M')+'）',src,count=1)
open(sys.argv[2],'w',encoding='utf-8').write(src)
print('patched',len(src))
