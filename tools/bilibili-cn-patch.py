import re,sys,datetime
src=open(sys.argv[1],encoding='utf-8').read()
src=src.replace('optimizeCdn=switch,false,tag=优化CDN','optimizeCdn=switch,true,tag=优化CDN（国内自动）')
src=re.sub(r'cdnHost=select,.*\n','',src)
src=src.replace(', ${cdnHost}','')
# feed/homepage: CDN optimize off (breaks homepage loading), playurl only
src='\n'.join(l.replace('${optimizeCdn}','optimizeCdn:false') if 'feed' in l and 'bilibili.json' in l else l for l in src.split('\n')).replace('${cdnHost}, ','')
for _f in ['bilibili.protobuf.response.js','bilibili.protobuf.request.js','bilibili.json.js']:
    src=src.replace('https://raw.githubusercontent.com/kokoryh/Sparkle/refs/heads/master/dist/'+_f,'https://raw.githubusercontent.com/674070168/loon-/main/scripts/'+_f)
rules="""DOMAIN-SUFFIX,mcdn.bilivideo.cn,REJECT
DOMAIN-SUFFIX,mcdn.bilivideo.com,REJECT
DOMAIN-SUFFIX,szbdyd.com,REJECT
DOMAIN-SUFFIX,mountaintoys.cn,REJECT
DOMAIN-KEYWORD,pcdn,REJECT
"""
if 'mcdn.bilivideo.cn,REJECT' not in src:
    src=src.replace('DEST-PORT,9102,REJECT-NO-DROP\n','DEST-PORT,9102,REJECT-NO-DROP\n'+rules)
src=re.sub(r'#!date=.*','#!date='+datetime.date.today().isoformat(),src)
src=src.replace('#!name=哔哩哔哩增强','#!name=哔哩哔哩增强（国内CDN版）')
open(sys.argv[2],'w',encoding='utf-8').write(src)
print('patched',len(src))
