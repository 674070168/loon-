import re,sys
src=open(sys.argv[1],encoding='utf-8').read()
# 1. optimizeCdn default on
src=src.replace('optimizeCdn=switch,false,tag=优化CDN','optimizeCdn=switch,true,tag=优化CDN（国内）')
# 2. cdnHost domestic options first, expand
src=re.sub(r'cdnHost=select,.*', 'cdnHost=select,"upos-sz-mirrorcos.bilivideo.com","upos-sz-mirrorali.bilivideo.com","upos-sz-mirrorhwo1.bilivideo.com","upos-sz-mirrorcoso1.bilivideo.com","upos-sz-mirroralio1.bilivideo.com","upos-sz-mirror14b.bilivideo.com",tag=国内CDN,desc=cos: 腾讯云；ali: 阿里云；hwo1: 华为云；coso1/alio1: 腾讯/阿里备用；14b: B站自建', src)
# 3. PCDN reject rules after DEST-PORT lines
rules="""DOMAIN-SUFFIX,mcdn.bilivideo.cn,REJECT
DOMAIN-SUFFIX,mcdn.bilivideo.com,REJECT
DOMAIN-SUFFIX,szbdyd.com,REJECT
DOMAIN-SUFFIX,mountaintoys.cn,REJECT
DOMAIN-KEYWORD,pcdn,REJECT
"""
if 'mcdn.bilivideo.cn,REJECT' not in src:
    src=src.replace('DEST-PORT,9102,REJECT-NO-DROP\n','DEST-PORT,9102,REJECT-NO-DROP\n'+rules)
src=src.replace('#!name=哔哩哔哩增强','#!name=哔哩哔哩增强（国内CDN版）')
open(sys.argv[2],'w',encoding='utf-8').write(src)
print('patched',len(src))
