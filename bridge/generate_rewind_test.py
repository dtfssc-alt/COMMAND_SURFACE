#!/usr/bin/env python3
"""Offline one-command experiment; never edits live Logic preferences."""
import sys, struct, uuid
from pathlib import Path
def chunks(b):
    if b[:4]!=b'MROF' or b[8:12]!=b'FCSS' or len(b)<12 or int.from_bytes(b[4:8],'little')!=len(b)-8:
        raise ValueError("Unknown container")
    i=12; out=[]
    while i<len(b):
        if i+8>len(b): raise ValueError("Truncated header")
        n=int.from_bytes(b[i+4:i+8],'little'); end=i+8+n
        if end>len(b): raise ValueError("Truncated chunk")
        out.append((b[i:i+4],b[i+8:end])); i=end
    return out
def field(k,v): return bytes([k,len(v)])+v
def build(b):
    c=chunks(b)
    zones=[i for i,(t,d) in enumerate(c) if t==b'RDAF' and d[2:3]==b'\x02' and b'\x02\x10COMMAND SURFACE\0' in d]
    if len(zones)!=1: raise ValueError("Dedicated zone not unique")
    i=zones[0]+1; j=i
    while j<len(c) and c[j][0]==b'RDAF' and c[j][1][2:3]==b'\x09': j+=1
    records=[d for t,d in c[i:j]]
    if len(records)!=4: raise ValueError("Expected four existing commands")
    expected={3:20,5:21,1299:22,15:23}
    for d in records:
        k=int.from_bytes(d[6:10],'little')
        if k not in expected or d[46:51]!=bytes([1,3,191,expected.pop(k),127]): raise ValueError("Unexpected assignment")
    if expected or b'\xbf\x18\x7f' in b: raise ValueError("Missing command or signal collision")
    templates=[d for d in records if d[6:10]==struct.pack('<I',3) and d[1]==1]
    if len(templates)!=1: raise ValueError("Unexpected play template")
    h=bytearray(templates[0][:46]);h[6:10]=struct.pack('<I',10)
    uid=uuid.uuid4().bytes
    if uid in b: raise ValueError("UUID collision")
    d=bytes(h)+field(1,b'\xbf\x18\x7f')+field(2,b'rewind\0')+field(3,'早戻し'.encode()+b'\0')+field(16,uid)+b'\0'
    new=c[:j]+[(b'RDAF',d)]+c[j:]
    body=b'FCSS'+b''.join(t+struct.pack('<I',len(v))+v for t,v in new)
    result=b'MROF'+struct.pack('<I',len(body))+body
    if chunks(result)!=new or new[:j]+new[j+1:]!=c: raise ValueError("Round-trip failed")
    return result
if __name__=='__main__':
    if len(sys.argv)!=3: sys.exit("usage: python3 generate_rewind_test.py INPUT OUTPUT")
    source,dest=map(Path,sys.argv[1:])
    if source.resolve()==dest.resolve(): sys.exit("Refusing to overwrite source")
    data=build(source.read_bytes())
    with dest.open('xb') as f: f.write(data)
    print(f"Generated {len(data)} bytes; input unchanged.")
