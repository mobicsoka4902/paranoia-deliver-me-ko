import sys,UnityPy,re,json
root=sys.argv[1]
env=UnityPy.load(root+'/DeliverMe_Data/level0')
R=re.compile(r'[\u4e00-\u9fff\uac00-\ud7a3]')
out=[]
for o in env.objects:
    if o.type.name!='MonoBehaviour': continue
    raw=o.get_raw_data()
    t=raw.decode('utf8','ignore')
    if not R.search(t): continue
    go=struct=None
    import struct
    fid,pid=struct.unpack_from('<iq',raw,0)
    gname=''
    try:
        gname=env.files[list(env.files)[0]].objects[pid].read().m_Name
    except Exception as e: gname='?'
    strs=re.findall(r'[^\x00-\x08\x0e-\x1f]{1,200}',t)
    out.append((o.path_id,gname,o.byte_size,[s for s in strs if R.search(s)]))
for x in out: print(x)
