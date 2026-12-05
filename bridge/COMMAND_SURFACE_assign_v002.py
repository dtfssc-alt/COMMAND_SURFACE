#!/usr/bin/env python3
"""COMMAND SURFACE assignment engine v0.0.2 — offline research only."""
import argparse
import hashlib
import struct
import sys
import uuid
from pathlib import Path

VERSION = '0.0.2'
ANCHORS = {3: 20, 5: 21, 1299: 22, 15: 23}
ZONE = b'\x02\x10COMMAND SURFACE\0'

def require(ok, message):
    if not ok:
        raise ValueError(message)

def chunks(b):
    require(len(b)>=12 and b[:4]==b'MROF' and b[8:12]==b'FCSS', 'unknown container')
    require(int.from_bytes(b[4:8], 'little')==len(b)-8, 'container length mismatch')
    out=[]; p=12
    while p<len(b):
        require(p+8<=len(b), 'truncated chunk header')
        end=p+8+int.from_bytes(b[p+4:p+8], 'little')
        require(end<=len(b), 'truncated chunk')
        out.append((b[p:p+4], b[p+8:end])); p=end
    return out

def pack(c):
    body=b'FCSS'+b''.join(t+struct.pack('<I',len(d))+d for t,d in c)
    return b'MROF'+struct.pack('<I',len(body))+body

def fields(d):
    p=46; out={}
    while p<len(d):
        k=d[p]; p+=1
        if k==0:
            require(p==len(d), 'trailing field data'); return out
        require(p<len(d), 'missing length'); n=d[p]; p+=1
        require(k not in out and p+n<=len(d), 'invalid field')
        out[k]=d[p:p+n]; p+=n
    raise ValueError('missing terminator')

def zone(c):
    z=[i for i,(t,d) in enumerate(c) if t==b'RDAF' and d[2:3]==b'\x02' and ZONE in d]
    require(len(z)==1, 'dedicated zone not unique')
    i=z[0]+1; j=i
    while j<len(c) and c[j][0]==b'RDAF' and c[j][1][2:3]==b'\x09': j+=1
    return i,j

def command_id(d): return int.from_bytes(d[6:10], 'little')

def layout(b):
    c=chunks(b); i,j=zone(c); ids={}; ccs=set(); uids=set(); templates=[]
    for _,d in c[i:j]:
        f=fields(d); k=command_id(d); s=f.get(1,b'')
        require(len(s)==3 and s[0]==0xbf and s[1]<=127 and s[2]==127, 'unexpected dedicated MIDI message')
        require(k not in ids and s[1] not in ccs, 'duplicate ID or CC in zone')
        ids[k]=s[1]; ccs.add(s[1])
        if 16 in f:
            u=f[16]; require(len(u)==16 and u not in uids, 'invalid or duplicate zone UUID'); uids.add(u)
        if k==3 and d[1] in (1,3):
            h=bytearray(d[:46]); h[1]=1
            templates.append(bytes(h))
    require(all(ids.get(k)==v for k,v in ANCHORS.items()), 'known anchor mapping mismatch')
    require(len(templates)==1, 'unsupported or missing play template (expected flag 1 or 3)')
    return c,i,j,ids,ccs,templates[0]

def field(k,v):
    require(len(v)<=255, 'field exceeds 255 bytes')
    return bytes([k,len(v)])+v

def label(s):
    require(isinstance(s,str) and s and '\0' not in s, 'invalid label')
    b=s.encode('utf-8')+b'\0'; require(len(b)<=255,'label too long'); return b

def build(b, assignments):
    c,i,j,ids,ccs,template=layout(b); additions=[]; used=set()
    for k,cc,name,ja in assignments:
        require(type(k)==int and 0<=k<=0xffffffff and k not in ids, 'invalid or duplicate command ID')
        require(type(cc)==int and 0<=cc<=127 and cc not in ccs, 'invalid or duplicate CC')
        signal=bytes([0xbf,cc,127]); require(signal not in b, 'possible MIDI signal collision in source')
        en,jp=label(name),label(ja)
        u=uuid.uuid4().bytes; require(u not in b and u not in used, 'UUID collision')
        h=bytearray(template); h[6:10]=struct.pack('<I',k)
        d=bytes(h)+field(1,signal)+field(2,en)+field(3,jp)+field(16,u)+b'\0'
        additions.append((b'RDAF',d)); ids[k]=cc; ccs.add(cc); used.add(u)
    require(additions,'no assignments')
    result=pack(c[:j]+additions+c[j:]); out=chunks(result)
    require(out[:j]+out[j+len(additions):]==c and out[j:j+len(additions)]==additions,'existing chunks changed')
    require(zone(out)==(i,j+len(additions)), 'zone boundary mismatch')
    require(len(result)-len(b)==sum(8+len(d) for _,d in additions),'length delta mismatch')
    require(layout(result)[3]==ids, 'result mapping mismatch')
    return result

def normalized_addition(before, after, n):
    c,i,j,_,_,_=layout(before); out=chunks(after)
    require(len(out)==len(c)+n and out[:j]+out[j+n:]==c, 'comparison changed existing chunks')
    return [(t,d[:46],{k:v for k,v in fields(d).items() if k!=16}) for t,d in out[j:j+n]]

def check(folder):
    third=folder/'Logic_CS_third.cs'; rewind=folder/'Logic_CS_rewind_test.cs'
    old=third.read_bytes(); historical=rewind.read_bytes()
    require((len(old),len(historical))==(96017,96116),'historical sizes mismatch')
    gen=build(old,[(10,24,'rewind','早戻し')])
    require(normalized_addition(old,gen,1)==normalized_addition(old,historical,1),'historical output differs')
    require(len(gen)==len(historical),'historical length differs')
    print('PASS rewind reproduction (UUID normalized)')
    # IDs 11 and 4 are candidates from existing CS records, not accepted commands.
    specs=[(11,25,'forward','早送り'),(4,26,'pause','一時停止')]
    gen=build(historical,specs)
    require(layout(gen)[3]=={**ANCHORS,10:24,11:25,4:26},'seven-command mapping mismatch')
    print('PASS two-command batch: 5 -> 7; existing chunks unchanged')
    for spec in [(10,27,'dup','重複'),(11,24,'dup','重複'),(11,128,'bad','不正'),(11,25,'x'*256,'不正')]:
        try: build(historical,[spec])
        except ValueError: continue
        raise ValueError('invalid assignment was accepted')
    print('PASS duplicate ID / CC / invalid range / label length rejection')
    require(third.read_bytes()==old and rewind.read_bytes()==historical,'source changed')
    print('PASS both source files unchanged')
    print('ALL PASS — memory-only; no files written; no MIDI sent.')

def prepare_current(folder, src):
    historical=(folder/'Logic_CS_rewind_test.cs').read_bytes()
    old=src.read_bytes()
    expected={**ANCHORS,10:24}
    a,ai,aj,am,_,at=layout(historical)
    c,i,j,m,_,t=layout(old)
    require(am==m==expected,'expected five accepted commands')
    require(t==at,'play header differs beyond verified flag')
    require(c[i-1]==a[ai-1],'dedicated zone header differs')
    print('PASS current play header matches historical template after flag normalization')
    result=build(old,[(11,25,'forward','早送り'),(4,26,'pause','一時停止')])
    out=chunks(result)
    require(layout(result)[3]=={**expected,11:25,4:26},'seven-command mapping mismatch')
    require(out[:j]+out[j+2:]==c,'current chunks changed')
    require(all(d[1]==1 for _,d in out[j:j+2]),'new flag mismatch')
    require(src.read_bytes()==old,'current source changed')
    print('PASS all current chunks preserved; 5 -> 7 commands')
    return old,result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--folder',type=Path,default=Path.home()/'Downloads')
    p.add_argument('--prepare-current',action='store_true')
    args=p.parse_args()
    print('COMMAND SURFACE assignment engine v'+VERSION)
    check(args.folder)
    if args.prepare_current:
        import subprocess
        running=subprocess.run(['pgrep','-x','Logic Pro'],stdout=subprocess.DEVNULL).returncode
        require(running==1,'Logic Pro must be closed (or process check failed)')
        src=Path.home()/'Library/Preferences/com.apple.logic.pro.cs'
        old,result=prepare_current(args.folder,src)
        baseline=args.folder/'COMMAND_SURFACE_baseline_v002.cs'
        dest=args.folder/'COMMAND_SURFACE_seven_candidate_v002.cs'
        require(not baseline.exists() and not dest.exists(),'output already exists; refusing overwrite')
        with baseline.open('xb') as f: f.write(old)
        with dest.open('xb') as f: f.write(result)
        require(src.read_bytes()==old,'current source changed; do not install candidate')
        require(baseline.read_bytes()==old and dest.read_bytes()==result,'output readback failed')
        print('Baseline:',baseline.name,len(old),'bytes SHA256:',hashlib.sha256(old).hexdigest())
        print('Candidate:',dest.name,len(result),'bytes SHA256:',hashlib.sha256(result).hexdigest())
        print('READY — live settings unchanged; no MIDI sent.')
if __name__=='__main__':
    try: main()
    except Exception as e: print('FAIL:',e); sys.exit(1)
