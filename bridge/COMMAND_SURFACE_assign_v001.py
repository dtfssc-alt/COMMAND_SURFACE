#!/usr/bin/env python3
"""COMMAND SURFACE assignment engine v0.0.1 — offline research only."""
import argparse
import hashlib
import struct
import sys
import uuid
from pathlib import Path

VERSION = '0.0.1'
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
        if k==3 and d[1]==1: templates.append(d[:46])
    require(all(ids.get(k)==v for k,v in ANCHORS.items()), 'known anchor mapping mismatch')
    require(len(templates)==1, 'play template not unique')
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

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--folder',type=Path,default=Path.home()/'Downloads'); p.add_argument('--make-forward',action='store_true',help='create separate offline candidate, never overwrite')
    args=p.parse_args(); print('COMMAND SURFACE assignment engine v'+VERSION); check(args.folder)
    if args.make_forward:
        src=args.folder/'Logic_CS_rewind_test.cs'; dest=args.folder/'COMMAND_SURFACE_forward_candidate_v001.cs'; old=src.read_bytes()
        result=build(old,[(11,25,'forward','早送り')]); require(src.read_bytes()==old,'source changed')
        with dest.open('xb') as f: f.write(result)
        print('Candidate created:',dest.name, len(result),'bytes; no Logic settings changed.')
if __name__=='__main__':
    try: main()
    except Exception as e: print('FAIL:',e); sys.exit(1)
