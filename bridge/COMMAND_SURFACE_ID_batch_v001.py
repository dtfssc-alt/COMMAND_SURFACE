#!/usr/bin/env python3
"""Offline marker batch; observed IDs only. Optional explicit installation; never sends MIDI."""
import argparse, hashlib, json, os, plistlib, shutil, subprocess, sys, tempfile, uuid
from pathlib import Path
sys.dont_write_bytecode=True
import COMMAND_SURFACE_assign_v002 as e
VERSION='0.0.1'
EXPECTED={3,4,5,7,10,11,14,15,1299}
PROVEN={3,7,10,14,1299}
def marker(k): return f'CSID_{k:04d}'.encode()+b'\0'
def record(h,f): return h[:46]+b''.join(e.field(k,v) for k,v in f.items())+b'\0'
def observed(c):
    return {e.command_id(d) for t,d in c if t==b'RDAF' and len(d)>=46 and d[2]==9}
def preset_ids(app):
    out=set()
    for name in ('Japanese.logikcs','U.S..logikcs'):
        p=app/'Contents/Resources/Key Commands'/name
        if not p.is_file(): continue
        with p.open('rb') as f: obj=plistlib.load(f)
        for field in ('KeyCommandColors','KeyCommandShortNames'):
            table=obj.get(field,{})
            e.require(isinstance(table,dict),'invalid preset table')
            for key in table:
                if isinstance(key,str) and key.isascii() and key.isdecimal() and 0<int(key)<=65535: out.add(int(key))
    return out

def build(old, extra):
    c=e.chunks(old); i,j=e.zone(c); current={}; sigs=set(); uids=set()
    for _,d in c[i:j]:
        k=e.command_id(d); f=e.fields(d); s=f.get(1,b''); u=f.get(16,b'')
        e.require(k not in current and len(s)==3 and s[0]==191 and 0<s[2]<=127 and s[1]<120 and s not in sigs,'unexpected current mapping')
        e.require(len(u)==16 and u not in uids and 2 in f and 3 in f,'unexpected existing fields')
        if k in PROVEN: e.require(f[2]==marker(k),'previous accepted marker missing')
        current[k]=d; sigs.add(s); uids.add(u)
    e.require(set(current)==EXPECTED,'expected nine-command marker test zone; do not overwrite another setup')
    ids=observed(c)|set(extra); e.require(all(type(k)==int and 0<k<=65535 for k in ids),'unexpected ID range')
    e.require(len(ids)<=256,'batch limit exceeded')
    missing=sorted(ids-set(current)); pool=(bytes([191,cc,v]) for cc in range(29,120) if bytes([191,cc]) not in old for v in range(1,128))
    out=list(c); additions=[]; mapping={}
    for idx in range(i,j):
        t,d=c[idx]; k=e.command_id(d); f=e.fields(d); f[2]=marker(k); new=record(d,f)
        e.require(new[:46]==d[:46] and e.fields(new)==f,'rename verification')
        out[idx]=(t,new); mapping[k]=f[1].hex()
    for k in missing:
        s=next(pool,None); e.require(s is not None and s not in sigs and s not in old,'signal collision'); sigs.add(s)
        u=uuid.uuid4().bytes; e.require(u not in old and u not in uids,'UUID collision'); uids.add(u)
        h=bytearray(current[3][:46]); h[1]=1; h[6:10]=k.to_bytes(4,'little')
        f={1:s,2:marker(k),3:marker(k),16:u}
        additions.append((b'RDAF',record(h,f))); mapping[k]=s.hex()
    result=e.pack(out[:j]+additions+out[j:]); new=e.chunks(result)
    e.require(e.zone(new)==(i,j+len(additions)) and new[:j]+new[j+len(additions):]==out,'roundtrip or zone mismatch')
    e.require(out[:i]==c[:i] and out[j:]==c[j:],'outside-zone change')
    for n in range(i,j):
        d=c[n][1]; a=out[n][1]; e.require(d[:46]==a[:46] and e.fields(a)=={**e.fields(d),2:marker(e.command_id(d))},'unexpected change')
    for (_,d),k in zip(new[j:j+len(additions)],missing):
        f=e.fields(d); e.require(e.command_id(d)==k and f[2]==marker(k) and f[1].hex()==mapping[k],'new record mismatch')
    e.require(set(mapping)==ids and len(set(mapping.values()))==len(ids),'mapping uniqueness')
    return result,mapping

def self_test():
    def r(k,cc,v=127):
        h=bytearray(46); h[1]=3; h[2]=9; h[6:10]=k.to_bytes(4,'little'); h[15]=9
        return b'RDAF',record(h,{1:bytes([191,cc,v]),2:marker(k) if k in PROVEN else b'old\0',3:b'label\0',16:uuid.uuid4().bytes})
    z=(b'RDAF',b'\0\0\x02'+e.ZONE)
    c=[r(82,1),z]+[r(k,20+n) for n,k in enumerate(sorted(EXPECTED))]+[(b'TEST',b'unchanged')]
    old=e.pack(c); result,m=build(old,{110,1012}); assert set(m)==EXPECTED|{82,110,1012}
    try: build(e.pack(c[:-2]+c[-1:]),set())
    except ValueError: pass
    else: raise AssertionError('invalid baseline accepted')
    print('PASS synthetic batch / unique IDs and signals / preserved chunks / invalid baseline rejection')

def quit_check():
    e.require(subprocess.run(['pgrep','-x','Logic Pro'],stdout=subprocess.DEVNULL).returncode==1,'Quit Logic Pro first')
def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--self-test',action='store_true'); p.add_argument('--install',action='store_true'); p.add_argument('--app',type=Path,default=Path('/Applications/Logic Pro.app')); a=p.parse_args()
    print('COMMAND SURFACE ID batch v'+VERSION); self_test()
    if a.self_test: return
    quit_check(); src=Path.home()/'Library/Preferences/com.apple.logic.pro.cs'; old=src.read_bytes(); known=preset_ids(a.app); result,m=build(old,known)
    folder=Path(tempfile.mkdtemp(prefix='COMMAND_SURFACE_ID_BATCH_',dir=Path.home()/'Downloads'))
    baseline=folder/'baseline.cs'; candidate=folder/'candidate.cs'; baseline.write_bytes(old); candidate.write_bytes(result)
    (folder/'markers.json').write_text(json.dumps(m,indent=2,sort_keys=True)+'\n')
    e.require(src.read_bytes()==old and baseline.read_bytes()==old and candidate.read_bytes()==result,'readback mismatch')
    print('Existing CS IDs:',len(observed(e.chunks(old))), 'Preset IDs:',len(known),'Total markers:',len(m))
    print('Folder:',folder); print('Baseline SHA256:',hashlib.sha256(old).hexdigest()); print('Candidate SHA256:',hashlib.sha256(result).hexdigest())
    if a.install:
        quit_check(); e.require(src.read_bytes()==old,'live settings changed; stop')
        fd,path=tempfile.mkstemp(prefix='.command-surface-',dir=src.parent); os.close(fd)
        try:
            shutil.copy2(src,path); Path(path).write_bytes(result)
            quit_check(); e.require(src.read_bytes()==old,'live settings changed; stop')
            os.replace(path,src); e.require(src.read_bytes()==result,'installation readback mismatch; backup available')
        finally:
            if os.path.exists(path): os.unlink(path)
        print('INSTALL PASS — backup retained; no MIDI sent. Open Logic and scan only.')
    else: print('READY — live settings unchanged; no MIDI sent.')
if __name__=='__main__':
    try: main()
    except Exception as ex: print('FAIL:',ex); sys.exit(1)
