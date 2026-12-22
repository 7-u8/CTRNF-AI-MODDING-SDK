"""[SDK] Origin: knowledge-folder examples/core/igz3.py (own code). Minimal IGZ reader used by ctrsdk.texture."""
"""IGZ v10 reader with any number of sections. References in the object section are
offsets whose top bits select the section (inferred: off >> 27)."""
import struct,collections,sys
def unpack_offsets(data,count):
    nib=[]
    for b in data: nib += (b&15, b>>4)
    out=[];prev=0;i=0
    for _ in range(count):
        v=0;sh=0
        while True:
            n=nib[i];i+=1;v|=(n&7)<<sh;sh+=3
            if not n&8: break
        prev = prev+v*4 if out else v*4; out.append(prev)
    return out
def read_strings(data,count):
    out=[];p=0
    for _ in range(count):
        e=data.index(b'\0',p); out.append(data[p:e].decode('latin1')); p=e+1
        if p&1: p+=1
    return out
class Igz:
    def __init__(s,raw):
        s.raw=raw; magic,ver,th,plat,cnt=struct.unpack_from('<5I',raw,0)
        s.secs=[]; at=0x14
        while True:
            z,off,ln,al=struct.unpack_from('<4I',raw,at)
            if off==0 and ln==0: break
            s.secs.append((off,ln)); at+=16
        s.fix={}; p=s.secs[0][0]
        for _ in range(cnt):
            tag,n,length,start=struct.unpack_from('<4sIII',raw,p)
            if length<16: raise ValueError('damaged fixup table')
            s.fix[tag.decode('latin1')]=(n,raw[p+start:p+length]); p+=length
        s.data=raw[s.secs[1][0]:s.secs[1][0]+s.secs[1][1]]
        s.types=read_strings(s.fix['TMET'][1],s.fix['TMET'][0])
        s.strings=read_strings(s.fix['TSTR'][1],s.fix['TSTR'][0]) if 'TSTR' in s.fix else []
        s.sizes=struct.unpack(f"<{len(s.types)}I",s.fix['MTSZ'][1][:4*len(s.types)])
        s.sites={t:set(unpack_offsets(s.fix[t][1],s.fix[t][0])) for t in ('RVTB','RSTT','ROFS','RPID','RHND') if t in s.fix}
        s.objs=sorted(s.sites['RVTB'])
    def sec_bytes(s,i): o,l=s.secs[i]; return s.raw[o:o+l]
    def tname(s,o): return s.types[struct.unpack_from('<Q',s.data,o)[0]]
    def u64(s,o): return struct.unpack_from('<Q',s.data,o)[0]
    def dump(s,o,n=None):
        t=s.tname(o); sz=n or s.sizes[s.types.index(t)]; out=[]
        for off in range(8,sz,4):
            a=o+off
            if a in s.sites.get('RSTT',()): out.append((off,'str',s.strings[s.u64(a)]))
            elif a in s.sites.get('ROFS',()): v=s.u64(a); out.append((off,'ref',hex(v)))
            elif a in s.sites.get('RPID',()): out.append((off,'pid',hex(s.u64(a))))
            elif a in s.sites.get('RHND',()): out.append((off,'hnd',hex(s.u64(a))))
            elif off%4==0:
                v=struct.unpack_from('<I',s.data,a)[0]
                if v: out.append((off,'u32',hex(v),round(struct.unpack_from('<f',s.data,a)[0],4)))
        return t,out
if __name__=='__main__':
    g=Igz(open(sys.argv[1],'rb').read())
    print('sections',[(hex(a),hex(b)) for a,b in g.secs])
    print(collections.Counter(g.tname(o) for o in g.objs))
    want=sys.argv[2:] 
    for o in g.objs:
        t=g.tname(o)
        if not want or t in want:
            print(hex(o),g.dump(o))
