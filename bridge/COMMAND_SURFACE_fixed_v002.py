#!/usr/bin/env python3
"""Fixed mapping v0.0.2: replace only the accepted exploration zone. Explicit install."""
import argparse, hashlib, json, os, plistlib, shutil, subprocess, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode=True
import COMMAND_SURFACE_assign_v002 as e
ROOT=Path(__file__).resolve().parent
CAT=ROOT/'COMMAND_SURFACE_Logic_12_4_ID_map_JA.json'
CAT_SHA='dc8a303e4c66a2e6302486b15d4347e2436ef38fa3a547de2b5d4d0bb5c9cb57'
PORT='COMMAND SURFACE Probe Input'
LIVE=Path.home()/'Library/Preferences/com.apple.logic.pro.cs'
ORIGINAL=Path.home()/'Downloads/Logic_CS_original.cs'
ANCHORS={3,4,5,7,10,11,14,15,1299}

def sha(b): return hashlib.sha256(b).hexdigest()
def marker(k): return f'CSID_{k:04d}'.encode()+b'\0'
def dump(x): return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
def load_catalog():
    raw=CAT.read_bytes(); e.require(sha(raw)==CAT_SHA,'catalog SHA256 differs')
    m=json.loads(raw); rows=m['commands']; ids={r['logic_id'] for r in rows}
    e.require(m['logic_version']=='12.4' and m['locale']=='ja' and len(rows)==2176 and len(ids)==2174 and min(ids)==1 and max(ids)==3911 and len({r['row'] for r in rows})==2176 and len({r['category'] for r in rows})==27,'catalog counts differ')
    e.require(all(type(k)==int for k in ids) and ANCHORS<=ids,'invalid IDs')
    return rows,ids

def parse_zone(b):
    c=e.chunks(b); i,j=e.zone(c); records={}; sigs=set(); uids=set()
    for tag,d in c[i:j]:
        k=e.command_id(d); f=e.fields(d); s=f.get(1,b''); u=f.get(16,b'')
        e.require(len(d)>=47 and d[2]==9 and k not in records and 1<=k<=4096,'unexpected dedicated record ID')
        e.require(len(s)==3 and s[0]==191 and s[1]<120 and 0<s[2]<=127 and s not in sigs,'unexpected dedicated signal')
        e.require(f.get(2)==marker(k) and len(u)==16 and u not in uids and 3 in f,'unexpected marker/UUID')
        records[k]=d; sigs.add(s); uids.add(u)
    return c,i,j,records

def build(old,rows,ids,bank=None):
    c,i,j,records=parse_zone(old)
    e.require(ids<=set(records),'missing accepted marker IDs: '+str(sorted(ids-set(records))[:20]))
    # Keep the dedicated zone header, and every byte of every other chunk.
    outside=e.pack(c[:i]+c[j:]); usable=[cc for cc in range(29,120) if cc not in (32,38,64,65,66,67,68,69,96,97,98,99,100,101) and bytes([191,cc]) not in outside]
    count=(len(ids)+126)//127
    if bank is None: bank=usable[:count]
    e.require(len(bank)==count and len(set(bank))==count and set(bank)<=set(usable),'insufficient/colliding CC bank')
    signals={k:bytes([191,bank[n//127],n%127+1]) for n,k in enumerate(sorted(ids))}
    e.require(len(set(signals.values()))==len(ids) and all(s[:2] not in outside for s in signals.values()),'signal collision')
    new=[]
    for k,d in records.items():
        if k not in ids: continue
        f=e.fields(d); e.require(d[46:51]==b'\x01\x03'+f[1],'unsupported MIDI field layout')
        replaced=d[:48]+signals[k]+d[51:]
        e.require(replaced[:48]==d[:48] and replaced[51:]==d[51:] and e.fields(replaced)=={**f,1:signals[k]},'non-MIDI field changed')
        new.append((b'RDAF',replaced))
    candidate=e.pack(c[:i]+new+c[j:]); out,a,b,actual=parse_zone(candidate)
    e.require(a==i and b==i+len(ids) and out[:a]+out[b:]==c[:i]+c[j:],'outside zone changed')
    e.require(set(actual)==ids and all(e.fields(d)[1]==signals[k] for k,d in actual.items()),'mapping mismatch')
    mapping={'schema_version':1,'engine_version':'0.0.2','logic_version':'12.4','catalog_sha256':CAT_SHA,'port':PORT,'channel':16,'cc_bank':bank,'encoding':'sorted_unique_id_rank_v1','release_value_reserved':0,'signals':{str(k):list(s) for k,s in signals.items()},'commands':rows}
    return candidate,mapping,len(records)-len(ids)

def quit_check():
    e.require(sys.platform=='darwin','live operation requires macOS')
    e.require(subprocess.run(['pgrep','-x','Logic Pro'],stdout=subprocess.DEVNULL).returncode==1,'Quit Logic Pro first')

def app_check():
    p=Path('/Applications/Logic Pro.app/Contents/Info.plist')
    with p.open('rb') as f: version=plistlib.load(f)['CFBundleShortVersionString']
    e.require(version in ('12.4','12.4.0'),'Unexpected Logic version: '+version)
    return version

def prepare(original):
    quit_check(); version=app_check(); rows,ids=load_catalog()
    # Historical reference is evidence only, not the generation source.
    pristine=original.read_bytes(); original_chunks=e.chunks(pristine)
    original_zones=[n for n,(tag,data) in enumerate(original_chunks) if tag==b'RDAF' and data[2:3]==b'\x02' and e.ZONE in data]
    e.require(len(original_zones)<=1,'historical reference has ambiguous COMMAND SURFACE zones')
    if original_zones:
        oi,oj=e.zone(original_chunks)
        historical_outside=original_chunks[:oi-1]+original_chunks[oj:]
    else:
        historical_outside=original_chunks
    old=LIVE.read_bytes(); result,mapping,removed=build(old,rows,ids)
    c,i,j,_=parse_zone(old)
    outside_matches_original=(c[:i-1]+c[j:]==historical_outside)
    folder=Path(tempfile.mkdtemp(prefix='COMMAND_SURFACE_FIXED_',dir=Path.home()/'Downloads'))
    for name,data in [('baseline.cs',old),('candidate.cs',result),('mapping.json',dump(mapping)),('original.cs',pristine)]:
        path=folder/name; path.write_bytes(data); e.require(path.read_bytes()==data,'write verification failed: '+name)
    report={'logic_version':version,'original_path':str(original),'original_sha256':sha(pristine),'historical_reference_has_zone':bool(original_zones),'baseline_sha256':sha(old),'candidate_sha256':sha(result),'mapping_sha256':sha(dump(mapping)),'input_records':2174+removed,'removed_non_catalog_ids':removed,'output_records':2174,'display_rows':2176,'cc_bank':mapping['cc_bank'],'outside_zone_unchanged':True,'current_outside_zone_matches_initial_original':outside_matches_original,'midi_sent':False}
    (folder/'prepare_report.json').write_bytes(dump(report)); e.require(LIVE.read_bytes()==old and original.read_bytes()==pristine,'source changed during preparation')
    print('PREPARE PASS — 2174 IDs / 2176 GUI rows; removed',removed,'non-catalog IDs; outside zone unchanged')
    print('Historical reference has COMMAND SURFACE zone:',bool(original_zones)); print('Historical reference vs current outside-zone identical:',outside_matches_original); print('Current outside-zone retained regardless of historical differences.'); print('CC bank:',mapping['cc_bank']);print('Folder:',folder); print('Live settings unchanged. To install:')
    import shlex
    print('python3 '+shlex.quote(str(Path(__file__).resolve()))+' --install '+shlex.quote(str(folder)))
    return folder

def check_folder(folder):
    rows,ids=load_catalog(); report=json.loads((folder/'prepare_report.json').read_bytes()); old=(folder/'baseline.cs').read_bytes(); result=(folder/'candidate.cs').read_bytes(); m=(folder/'mapping.json').read_bytes(); original=(folder/'original.cs').read_bytes()
    e.require(all(sha(data)==report[key] for data,key in [(old,'baseline_sha256'),(result,'candidate_sha256'),(m,'mapping_sha256'),(original,'original_sha256')]),'prepared files changed')
    rebuilt,expected,_=build(old,rows,ids,json.loads(m)['cc_bank']); e.require(result==rebuilt and m==dump(expected),'prepared mapping/candidate verification failed')
    return old,result,expected

def install(folder):
    quit_check(); app_check(); old,result,m=check_folder(folder)
    e.require(LIVE.read_bytes()==old,'live settings changed since preparation; prepare again')
    fd,p=tempfile.mkstemp(prefix='.command-surface-',dir=LIVE.parent); os.close(fd)
    try:
        shutil.copy2(LIVE,p); Path(p).write_bytes(result); e.require(Path(p).read_bytes()==result,'temporary write mismatch')
        quit_check(); e.require(LIVE.read_bytes()==old,'live settings changed; stopped')
        os.replace(p,LIVE); e.require(LIVE.read_bytes()==result,'installation readback mismatch; baseline available')
    finally:
        if os.path.exists(p): os.unlink(p)
    (ROOT/'LAST_INSTALLED_FOLDER.txt').write_text(str(folder)+'\n')
    print('INSTALL PASS — 2174 registered candidates. No MIDI sent. Open Logic and test.')

def verify(folder):
    quit_check(); _,_,mapping=check_folder(folder); live=LIVE.read_bytes(); _,_,_,actual=parse_zone(live)
    expected={int(k):bytes(v) for k,v in mapping['signals'].items()}
    e.require(set(actual)==set(expected) and all(e.fields(d)[1]==expected[k] for k,d in actual.items()),'Logic saved mapping differs')
    (folder/'verify_report.json').write_bytes(dump({'saved_sha256':sha(live),'records':len(actual),'mapping_match':True}))
    print('VERIFY PASS — Logic-resaved 2174 IDs and signals match. Execution not implied.')

def main():
    p=argparse.ArgumentParser(description=__doc__); g=p.add_mutually_exclusive_group(); g.add_argument('--install',type=Path);g.add_argument('--verify',type=Path); p.add_argument('--original',type=Path,default=ORIGINAL); a=p.parse_args()
    if a.install: install(a.install)
    elif a.verify: verify(a.verify)
    else: prepare(a.original)
if __name__=='__main__':
    try: main()
    except Exception as exc: print('FAIL:',exc,file=sys.stderr);sys.exit(1)
