from tools.experiments.game_sequence_samples_1501f72c_match import *
from collections import Counter,defaultdict,deque
helpers=(B/'tools/experiments/game_composite_preset_150b5a3c_image.py').read_text()
for name in ('headers','token'):
    node=next(n for n in ast.parse(helpers).body if isinstance(n,ast.FunctionDef)and n.name==name)
    exec(compile(ast.get_source_segment(helpers,node),'<qualified-ELF-'+name+'>','exec'),globals())
ENTRY=0x1501F72C

def predict(before,reference):
    expected=bytearray(before);original=(O/'original-target.bin').read_bytes();assert len(original)==1376
    old,refs=payload(B/('conker/build/'+SOURCE+'.o'),FN);assert old==struct.pack('>7I',0xAFA40000,0xAFA50004,0xAFA60008,0xAFA7000C,0x1025,0x03e00008,0)and not refs
    at=elf_slot_offset(before,ENTRY,1376);assert before[at:at+28]==old and not any(before[at+28:at+1376]);expected[at:at+1376]=original
    hits=[(p,r)for p,n,r,_ in symbol_rows(before)if n==FN];assert len(hits)==1
    pos,row=hits[0];assert row[1:3]==(ENTRY,28)and row[5]==5;struct.pack_into('>I',expected,pos+8,1376)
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
