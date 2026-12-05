#!/usr/bin/env python3
"""COMMAND SURFACE offline verification v0.0.1. No file writes or MIDI."""
import hashlib
import sys
import uuid
from pathlib import Path

SOURCE_SHA = 'ea8a76e8503da1f7347eaab8920559e1674b37e90c546bed8e8d4397b6aa6dad'

def require(condition, message):
    if not condition:
        raise ValueError(message)

def chunks(b):
    require(len(b) >= 12 and b[:4] == b'MROF' and b[8:12] == b'FCSS', 'container signature')
    require(int.from_bytes(b[4:8], 'little') == len(b)-8, 'container length')
    out=[]; pos=12
    while pos < len(b):
        require(pos+8 <= len(b), 'truncated chunk header')
        end=pos+8+int.from_bytes(b[pos+4:pos+8], 'little')
        require(end <= len(b), 'truncated chunk body')
        out.append((b[pos:pos+4], b[pos+8:end])); pos=end
    return out

def zone(c):
    z=[i for i,(t,d) in enumerate(c) if t==b'RDAF' and d[2:3]==b'\x02' and b'\x02\x10COMMAND SURFACE\0' in d]
    require(len(z)==1, 'dedicated zone not unique')
    i=z[0]+1; j=i
    while j<len(c) and c[j][0]==b'RDAF' and c[j][1][2:3]==b'\x09': j+=1
    return i,j

def fields(d):
    p=46; out={}
    while p<len(d):
        k=d[p]; p+=1
        if k==0:
            require(p==len(d), 'trailing bytes after terminator'); return out
        require(p<len(d), 'missing field length')
        n=d[p]; p+=1
        require(p+n<=len(d) and k not in out, 'invalid field')
        out[k]=d[p:p+n]; p+=n
    raise ValueError('missing terminator')

def cmdid(d): return int.from_bytes(d[6:10],'little')

def verify(before, after):
    a,b=chunks(before),chunks(after)
    i,j=zone(a)
    require(j-i==4, 'expected four original zone commands')
    require(zone(b)==(i,j+1), 'new record outside dedicated zone')
    require(len(b)==len(a)+1 and b[:j]+b[j+1:]==a, 'existing blocks changed or wrong insertion')
    expected={3:20,5:21,1299:22,15:23}
    for _,d in a[i:j]:
        k=cmdid(d)
        require(k in expected and fields(d).get(1)==bytes([0xbf,expected[k],127]), 'original command mapping mismatch')
        del expected[k]
    require(not expected, 'missing original command')
    tag,d=b[j]
    require(tag==b'RDAF' and cmdid(d)==10, 'new command ID')
    p=[v for _,v in a[i:j] if cmdid(v)==3 and v[1]==1]
    require(len(p)==1 and d[:6]==p[0][:6] and d[10:46]==p[0][10:46], 'template header mismatch')
    f=fields(d)
    require(list(f)==[1,2,3,16] and f[1]==b'\xbf\x18\x7f' and f[2]==b'rewind\0' and f[3]=='早戻し\0'.encode(), 'new assignment fields')
    uid=f[16]
    require(len(uid)==16 and uuid.UUID(bytes=uid).version==4 and uid not in before, 'UUID invalid or collision')
    require(b'\xbf\x18\x7f' not in before, 'CC collision in source')
    require(len(after)-len(before)==len(d)+8==99, 'unexpected length delta')
    # Normalized bytes allow comparison of outputs with different random UUIDs.
    normalized=d[:-17]+b'\0'*16+d[-1:]
    return len(a),len(b),j,normalized

def main():
    folder=Path(sys.argv[1]).expanduser() if len(sys.argv)>1 else Path.home()/'Downloads'
    source=folder/'generate_rewind_test.py'
    a=folder/'Logic_CS_third.cs'; b=folder/'Logic_CS_rewind_test.cs'
    for p in (source,a,b): require(p.is_file(), f'missing: {p.name}')
    snapshot=[p.read_bytes() for p in (source,a,b)]
    code,old,new=snapshot
    digest=hashlib.sha256(code).hexdigest()
    print('Generator SHA256:',digest)
    require(digest==SOURCE_SHA, 'generator differs from recovered original; no execution')
    print('PASS generator original hash')
    print(f'Historical sizes: {len(old)} -> {len(new)} bytes')
    require((len(old),len(new))==(96017,96116), 'historical file size mismatch')
    x=verify(old,new)
    print(f'PASS historical structure: {x[0]} -> {x[1]} blocks; existing blocks unchanged; insert index {x[2]}')
    print('PASS ID=10 / CC=24 / channel=16 / UUIDv4 unique / +99 bytes')
    # Execute only the exact known original, in memory, with no CLI writes.
    env={'__name__':'command_surface_recovered_generator'}
    exec(compile(code,str(source),'exec'),env)
    rebuilt=env['build'](old)
    y=verify(old,rebuilt)
    require(x==y,'reproduction differs apart from random UUID')
    print('PASS original generator reproduction (UUID normalized)')
    require([p.read_bytes() for p in (source,a,b)]==snapshot,'input files changed during test')
    print('PASS all three source files unchanged')
    print('ALL PASS — no configuration files written; no MIDI sent.')

if __name__=='__main__':
    try: main()
    except Exception as exc:
        print('FAIL:',exc); sys.exit(1)
