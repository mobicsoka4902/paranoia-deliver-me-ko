import sys,UnityPy,re
H=re.compile('[\uac00-\ud7a3]'.encode('utf8').decode() )
root=sys.argv[1]
for f in ['sharedassets0.assets','resources.assets','level0','globalgamemanagers.assets']:
    env=UnityPy.load(root+'/'+f)
    for o in env.objects:
        if o.type.name not in ('MonoBehaviour','TextAsset'): continue
        raw=o.get_raw_data()
        t=raw.decode('utf8','ignore')
        n=len(re.findall('[\uac00-\ud7a3]+',t))
        if n:
            nm=''
            try: nm=o.read_typetree().get('m_Name','') if o.type.name=='TextAsset' else ''
            except Exception: pass
            print(f,o.type.name,o.path_id,o.byte_size,n,nm, re.findall('[\uac00-\ud7a3][^\x00]{0,30}',t)[:3])
