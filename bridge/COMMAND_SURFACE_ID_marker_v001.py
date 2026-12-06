#!/usr/bin/env python3
"""Prepare an offline marker-only discovery candidate. No MIDI or live writes."""
import sys, tempfile, subprocess, uuid, hashlib, shutil
from pathlib import Path
sys.dont_write_bytecode=True
import COMMAND_SURFACE_assign_v002 as e
EXPECTED={3,4,5,10,11,15,1299}
MARK={3,10,1299}
ADD={7,14}
def marker(k): return f'CSID_{k:04d}'.encode()+b'\0'
def record(d,f): return d[:46]+b''.join(e.field(k,v) for k,v in f.items())+b'\0'
def build(old):
    c=e.chunks(old); i,j=e.zone(c); m={}; sigs=set(); uids=set()
    for _,d in c[i:j]:
        k=e.command_id(d); f=e.fields(d); s=f.get(1,b''); u=f.get(16,b'')
        e.require(k not in m and k in EXPECTED and len(s)==3 and s[0]==191 and 0<s[2]<=127 and s[1]<120 and s not in sigs,'unexpected existing mapping')
        e.require(len(u)==16 and u not in uids and 2 in f and 3 in f,'unexpected existing fields')
        m[k]=d; sigs.add(s); uids.add(u)
    e.require(set(m)==EXPECTED,'expected seven-command dedicated zone')
    e.require(all(k in {e.command_id(d) for t,d in c if t==b'RDAF' and len(d)>=46 and d[2]==9} for k in ADD),'candidate ID absent in existing records')
    cc=next((n for n in range(28,120) if bytes([191,n]) not in old),None)
    e.require(cc is not None,'no unused test CC')
    out=list(c)
    for idx in range(i,j):
        t,d=c[idx]; k=e.command_id(d)
        if k in MARK:
            f=e.fields(d); f[2]=marker(k); new=record(d,f)
            e.require(new[:46]==d[:46] and e.fields(new)==f,'rename verification')
            out[idx]=(t,new)
    additions=[]
    for v,k in enumerate(sorted(ADD),1):
        d=m[3]; h=bytearray(d[:46]); h[1]=1; h[6:10]=k.to_bytes(4,'little')
        u=uuid.uuid4().bytes; e.require(u not in old and u not in uids,'UUID collision'); uids.add(u)
        f={1:bytes([191,cc,v]),2:marker(k),3:marker(k),16:u}
        additions.append((b'RDAF',record(bytes(h),f)))
    result=e.pack(out[:j]+additions+out[j:]); new=e.chunks(result)
    e.require(e.zone(new)==(i,j+len(ADD)) and new[:j]+new[j+len(ADD):]==out,'roundtrip or zone mismatch')
    for n,(t,d) in enumerate(c):
        if i<=n<j and e.command_id(d) in MARK:
            e.require(out[n][1][:46]==d[:46] and e.fields(out[n][1])=={**e.fields(d),2:marker(e.command_id(d))},'unexpected rename diff')
        else: e.require(out[n]==c[n],'original chunk modified')
    return result,cc

def self_test():
    def r(k,cc,v=127):
        h=bytearray(46); h[1]=3; h[2]=9; h[6:10]=k.to_bytes(4,'little'); h[15]=9
        return b'RDAF',record(bytes(h),{1:bytes([191,cc,v]),2:b'old\0',3:b'label\0',16:uuid.uuid4().bytes})
    z=(b'RDAF',b'\0\0\x02'+e.ZONE)
    c=[r(7,1),r(14,2),z]+[r(k,20+n) for n,k in enumerate(sorted(EXPECTED))]+[(b'TEST',b'unchanged')]
    old=e.pack(c); result,cc=build(old); assert len(e.chunks(result))==len(c)+2
    try: build(e.pack(c[:-2]+c[-1:]))
    except ValueError: pass
    else: raise AssertionError('bad baseline accepted')
    print('PASS synthetic marker rename / candidate insertion / preserved original chunks / invalid baseline rejection')

def main():
    self_test()
    if '--self-test' in sys.argv: return
    e.require(subprocess.run(['pgrep','-x','Logic Pro'],stdout=subprocess.DEVNULL).returncode==1,'Quit Logic Pro first')
    src=Path.home()/'Library/Preferences/com.apple.logic.pro.cs'; old=src.read_bytes(); result,cc=build(old)
    folder=Path(tempfile.mkdtemp(prefix='COMMAND_SURFACE_MARKER_',dir=Path.home()/'Downloads'))
    try:
        (folder/'baseline.cs').write_bytes(old); (folder/'candidate.cs').write_bytes(result)
        e.require(src.read_bytes()==old and (folder/'baseline.cs').read_bytes()==old and (folder/'candidate.cs').read_bytes()==result,'readback failed')
    except Exception:
        shutil.rmtree(folder); raise
    print('Renamed controls: 3, 10, 1299; added display-only research candidates: 7, 14')
    print('Test CC:',cc,'(do not send MIDI)')
    print('Baseline SHA256:',hashlib.sha256(old).hexdigest())
    print('Candidate SHA256:',hashlib.sha256(result).hexdigest())
    print('Folder:',folder)
    print('READY — live settings unchanged; no MIDI sent.')
if __name__=='__main__':
    try: main()
    except Exception as exc: print('FAIL:',exc); sys.exit(1)
