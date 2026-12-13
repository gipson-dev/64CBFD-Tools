from tools.experiments.game_actor_dependency_order_1502bee4_match import *
from collections import Counter,defaultdict,deque
import ast
helpers=(B/'tools/experiments/game_composite_preset_150b5a3c_image.py').read_text()
for name in ('headers','token'):
    node=next(n for n in ast.parse(helpers).body if isinstance(n,ast.FunctionDef)and n.name==name)
    exec(compile(ast.get_source_segment(helpers,node),'<qualified-ELF-'+name+'>','exec'),globals())
ENTRY=0x1502BEE4

def predict(before,reference):
    expected=bytearray(before);original=(O/'original-target.bin').read_bytes();assert len(original)==704
    old,refs=payload(B/('conker/build/'+SOURCE+'.o'),FN);assert len(old)==700 and tuple(bound_blob(old,refs,SYMBOLS))==tuple(bound_blob(*payload(O/'baseline-v4-owner.o',FN),SYMBOLS))
    at=elf_slot_offset(before,ENTRY,704);assert before[at:at+700]==struct.pack('>175I',*bound_blob(old,refs,SYMBOLS)) and before[at+700:at+704]==bytes(4);expected[at:at+704]=original
    hits=[(p,r)for p,n,r,_ in symbol_rows(before)if n==FN];assert len(hits)==1
    pos,row=hits[0];assert row[1:3]==(ENTRY,700)and row[5]==5;struct.pack_into('>I',expected,pos+8,704)
    h,hr=headers(expected),headers(reference);assert h==hr and expected[:52]==reference[:52]and len(expected)==len(reference)
    old,new=list(symbol_rows(expected)),list(symbol_rows(reference));assert Counter(token(n,r)for _,n,r,_ in old)==Counter(token(n,r)for _,n,r,_ in new)
    moved=sum(a[1]!=b[1]for a,b in zip(old,new));definitions=defaultdict(deque)
    for _,n,r,_ in old:definitions[token(n,r)].append(r)
    pool=bytearray(h['.strtab'][5]);covered=bytearray(len(pool));covered[0]=1
    for pos,n,r,_ in new:
        prior=definitions[token(n,r)].popleft();struct.pack_into('>IIIBBH',expected,pos,r[0],*prior[1:]);encoded=n.encode()+b'\0';start=r[0];assert start+len(encoded)<=len(pool)
        for i,v in enumerate(encoded):assert not covered[start+i]or pool[start+i]==v;pool[start+i]=v;covered[start+i]=1
    assert not any(definitions.values())and all(covered)
    start=h['.strtab'][4];expected[start:start+len(pool)]=pool
    assert expected==reference,'Unaccounted whole-image delta'
    return bytes(expected),moved
