"""Pinned raw payload and expected-word/binding guarded projection."""
from pathlib import Path
import json,struct,sys
from tools.experiments import game_matrix_position_query_15037698_match as p
R,O=p.R,p.O
def relocations(text):return []if text=='-'else [tuple(part.split(':',1))for part in text.split('|')]
def normalize(blob,bindings):
    out=list(struct.unpack('>122I',blob));bindings={at:list(rows)for at,rows in bindings.items()}
    rows=json.loads((O/'new-guard-rows.json').read_bytes());assert len(rows)==75
    for row in rows:
        at=int(row['offset'],16);i=at//4;assert out[i]==int(row['expected'],16)and bindings.get(at,[])==relocations(row['expected_relocations'])
        assert row['omit']=='false'and not row['insert_after'];out[i]=int(row['replacement'],16);new=relocations(row['replacement_relocations'])
        if new:bindings[at]=new
        else:bindings.pop(at,None)
    return struct.pack('>122I',*out),bindings
def streams():
    original=list(struct.unpack('>122I',(O/'original-target.bin').read_bytes()));blob,refs=p.payload(O/'selected-owner.o',p.FN);raw=p.bound_blob(blob,refs,p.SYMBOLS);data,bindings=normalize(blob,refs);projected=p.bound_blob(data,bindings,p.SYMBOLS)
    assert projected==original and p.payload(O/'selected-generated.o',p.FN)==(data,bindings)
    return original,raw,projected
