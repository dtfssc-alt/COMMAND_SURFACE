#!/usr/bin/env python3
"""Read-only Logic CS chunk inspection. Never writes a configuration file."""
import argparse
import collections
import json
import struct
from pathlib import Path

def chunks(data):
    if len(data)<12 or data[:4]!=b"MROF" or data[8:12]!=b"FCSS":
        raise ValueError("Unknown container")
    if struct.unpack_from("<I",data,4)[0]!=len(data)-8:
        raise ValueError("Container size mismatch")
    pos=12
    while pos<len(data):
        if pos+8>len(data): raise ValueError("Truncated header")
        tag=data[pos:pos+4]
        size=struct.unpack_from("<I",data,pos+4)[0]
        end=pos+8+size
        if end>len(data): raise ValueError("Truncated chunk")
        yield pos,tag,data[pos+8:end]
        pos=end

def fields(d):
    pos=46
    out={}
    while pos<len(d):
        k=d[pos]; pos+=1
        if k==0:
            if pos!=len(d): raise ValueError("Unexpected trailing bytes")
            return out
        if pos>=len(d): raise ValueError("Missing length")
        n=d[pos];pos+=1
        if pos+n>len(d) or k in out: raise ValueError("Invalid field")
        out[k]=d[pos:pos+n];pos+=n
    raise ValueError("Missing terminator")

def inspect(data):
    counts=collections.Counter()
    ids=collections.defaultdict(set)
    records=0
    for _,tag,d in chunks(data):
        counts[tag.decode("ascii",errors="replace")]+=1
        if tag!=b"RDAF" or len(d)<46 or d[2]!=9: continue
        f=fields(d)
        records+=1
        number=int.from_bytes(d[6:10],"little")
        label=f.get(3,b"").rstrip(b"\0").decode("utf-8")
        if label: ids[number].add(label)
        else: ids[number]
    return {"bytes":len(data),"chunks":dict(counts),"class9_records":records,
            "candidate_ids":len(ids),"named_ids":{k:sorted(v) for k,v in ids.items() if v}}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("file",type=Path)
    args=p.parse_args()
    print(json.dumps(inspect(args.file.read_bytes()),ensure_ascii=False,indent=2))
