#!/usr/bin/env python3
"""Incremental numeric-ID marker discovery. No MIDI. Explicit installation only."""
import argparse, hashlib, json, os, shutil, subprocess, sys, tempfile, uuid, re, time, shlex
from pathlib import Path
sys.dont_write_bytecode=True
import COMMAND_SURFACE_assign_v002 as e
VERSION='0.0.4'
ANCHORS={3,4,5,7,10,11,14,15,1299}
def marker(k): return f'CSID_{k:04d}'.encode()+b'\0'
def record(h,f): return bytes(h[:46])+b''.join(e.field(k,v) for k,v in f.items())+b'\0'
def build(old,lo=1,hi=4096):
    e.require(type(lo)==int and type(hi)==int and 1<=lo<=hi<=65535 and hi-lo+1<=4096,'trial range must contain at most 4096 IDs')
    c=e.chunks(old); i,j=e.zone(c); current={}; sigs=set(); uids=set()
    for _,d in c[i:j]:
        k=e.command_id(d); f=e.fields(d); s=f.get(1,b''); u=f.get(16,b'')
        e.require(k not in current and len(s)==3 and s[0]==191 and s[1]<120 and 0<s[2]<=127 and s not in sigs,'unexpected current mapping')
        e.require(f.get(2)==marker(k) and len(u)==16 and u not in uids and 3 in f,'unexpected marker record')
        current[k]=d; sigs.add(s); uids.add(u)
    e.require(ANCHORS<=set(current) and len(current)>=132,'expected accepted batch marker zone (at least 132 records)')
    missing=sorted(set(range(lo,hi+1))-set(current)); e.require(missing,'range already registered')
    # Use only CC prefixes absent everywhere in baseline, including other zones.
    free_cc=[cc for cc in range(29,120) if bytes([191,cc]) not in old]
    e.require(len(free_cc)*127>=len(missing),f'not enough collision-free trial slots: {len(free_cc)*127} for {len(missing)} IDs; no changes made')
    pool=(bytes([191,cc,v]) for cc in free_cc for v in range(1,128))
    additions=[]; mapping={}
    for k in missing:
        s=next(pool,None); e.require(s is not None and s not in sigs and s not in old,'signal collision'); sigs.add(s)
        u=uuid.uuid4().bytes; e.require(u not in old and u not in uids,'UUID collision'); uids.add(u)
        h=bytearray(current[3][:46]); h[1]=1; h[6:10]=k.to_bytes(4,'little')
        f={1:s,2:marker(k),3:marker(k),16:u}
        additions.append((b'RDAF',record(h,f))); mapping[k]=s.hex()
    result=e.pack(c[:j]+additions+c[j:]); new=e.chunks(result)
    e.require(new[:j]+new[j+len(additions):]==c and new[j:j+len(additions)]==additions,'existing chunks changed')
    e.require(e.zone(new)==(i,j+len(additions)),'zone boundary mismatch')
    for (_,d),k in zip(new[j:j+len(additions)],missing):
        f=e.fields(d); e.require(e.command_id(d)==k and f[2]==marker(k) and f[1].hex()==mapping[k],'new record mismatch')
    e.require(len(sigs)==len(current)+len(missing) and len(uids)==len(sigs),'uniqueness failure')
    return result,mapping,len(current)
def self_test():
    ids=sorted(ANCHORS|set(range(100,240)))
    zone=(b'RDAF',b'\0\0\x02'+e.ZONE)
    def r(k,n):
        h=bytearray(46); h[1]=3; h[2]=9; h[6:10]=k.to_bytes(4,'little'); h[15]=9
        return b'RDAF',record(h,{1:bytes([191,20+n//127,1+n%127]),2:marker(k),3:b'label\0',16:uuid.uuid4().bytes})
    old=e.pack([(b'TEST',b'keep')]+[zone]+[r(k,n) for n,k in enumerate(ids)]+[(b'TEST',b'keep2')]); result,m,n=build(old)
    assert set(m)==set(range(1,4097))-set(ids) and n==len(ids)
    for lo,hi in [(0,64),(1,4097),(200,100)]:
        try: build(old,lo,hi)
        except ValueError: pass
        else: raise AssertionError('invalid range accepted')
    print('PASS synthetic append / existing chunks preserved / unique signals / invalid range rejection')
def quit_check():
    e.require(subprocess.run(['pgrep','-x','Logic Pro'],stdout=subprocess.DEVNULL).returncode==1,'Quit Logic Pro first')
def atomic_replace(src,old,result):
    quit_check(); e.require(src.read_bytes()==old,'live settings changed; stop')
    fd,path=tempfile.mkstemp(prefix='.command-surface-',dir=src.parent); os.close(fd)
    try:
        shutil.copy2(src,path); Path(path).write_bytes(result)
        quit_check(); e.require(src.read_bytes()==old,'live settings changed; stop')
        os.replace(path,src); e.require(src.read_bytes()==result,'readback mismatch; backup available')
    finally:
        if os.path.exists(path): os.unlink(path)
def scan():
    downloads=Path.home()/'Downloads'
    swift=downloads/'COMMAND_SURFACE_AX_scan_v002.swift'
    e.require(swift.is_file(),'AX scan v002.swift not found in Downloads')
    folder=Path(tempfile.mkdtemp(prefix='COMMAND_SURFACE_ID_RESULTS_',dir=downloads))
    dest=folder/'COMMAND_SURFACE_ID_ALL.txt'
    print('Switch to Logic now and open the Key Commands window (Option-K).',flush=True)
    time.sleep(10)
    with dest.open('wb') as out:
        rc=subprocess.run(['swift',str(swift)],stdout=out,stderr=subprocess.STDOUT).returncode
    raw=dest.read_text(encoding='utf-8',errors='replace')
    pairs=re.findall(r'^MARKER row (\d+): (.*?) \|\|.*?\bCSID_(\d+)\b',raw,re.M)
    ids=[int(k) for _,_,k in pairs]; rows=[int(r) for r,_,_ in pairs]
    summary=re.search(r'Readable command rows: (\d+), marker rows: (\d+)',raw)
    complete=bool(rc==0 and summary and int(summary[1])==2176 and int(summary[2])==len(ids)==2176 and len(set(ids))==len(set(rows))==2176 and ANCHORS<=set(ids) and 'DONE' in raw)
    print('Result file:',dest)
    print('Unique IDs:',len(set(ids)),'/ 2176')
    print('FULL COVERAGE CANDIDATE — verify names against catalog' if complete else 'PARTIAL / CHECK REQUIRED — attach result file even if incomplete')
    if rc: print('Swift exit status:',rc)

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--self-test',action='store_true'); p.add_argument('--install',action='store_true'); p.add_argument('--scan',action='store_true'); p.add_argument('--start',type=int,default=1); p.add_argument('--end',type=int,default=4096); a=p.parse_args()
    if a.scan:
        e.require(not a.install and not a.self_test,'--scan must be used separately'); scan(); return
    print('COMMAND SURFACE ID batch v'+VERSION); self_test()
    if a.self_test: return
    quit_check(); src=Path.home()/'Library/Preferences/com.apple.logic.pro.cs'; old=src.read_bytes(); result,m,n=build(old,a.start,a.end)
    folder=Path(tempfile.mkdtemp(prefix='COMMAND_SURFACE_ID_FULL_',dir=Path.home()/'Downloads'))
    baseline=folder/'baseline.cs'; candidate=folder/'candidate.cs'; baseline.write_bytes(old); candidate.write_bytes(result)
    (folder/'markers_added.json').write_text(json.dumps(m,indent=2,sort_keys=True)+'\n')
    e.require(src.read_bytes()==old and baseline.read_bytes()==old and candidate.read_bytes()==result,'readback mismatch')
    print('Existing markers:',n,'New trial IDs:',len(m),'Total:',n+len(m)); print('Range:',a.start,a.end); print('Folder:',folder)
    print('Baseline SHA256:',hashlib.sha256(old).hexdigest()); print('Candidate SHA256:',hashlib.sha256(result).hexdigest())
    print('Restore after quitting Logic:', 'cp',shlex.quote(str(baseline)),shlex.quote(str(src)))
    if a.install:
        atomic_replace(src,old,result); print('INSTALL PASS — backup retained; no MIDI sent. Open Logic and scan only.')
    else: print('READY — live settings unchanged; no MIDI sent.')
if __name__=='__main__':
    try: main()
    except Exception as ex: print('FAIL:',ex); sys.exit(1)
