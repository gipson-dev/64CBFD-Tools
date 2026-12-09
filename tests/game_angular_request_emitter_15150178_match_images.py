from tools.experiments.game_angular_request_emitter_15150178_match import *
from collections import Counter,defaultdict,deque
ENTRY=0x15150178
CHANGED="build/"+SOURCE+".o"
helpers=(B/'tools/experiments/game_composite_preset_150b5a3c_image.py').read_text()
for name in ('headers','token'):
    node=next(n for n in ast.parse(helpers).body if isinstance(n,ast.FunctionDef) and n.name==name)
    exec(compile(ast.get_source_segment(helpers,node),'<qualified-ELF-'+name+'>','exec'),globals())
def predict(before,reference):
    expected=bytearray(before);root=(O/'original-slot.bin').read_bytes();assert len(root)==648
    at=elf_slot_offset(before,ENTRY,648);data,refs=payload(B/('conker/'+CHANGED),FN)
    assert not refs and data==struct.pack('>6I',0xafa40000,0xafa50004,0xafa60008,0xafa7000c,0x03e00008,0)
    assert before[at:at+24]==data and not any(before[at+24:at+648]);expected[at:at+648]=root
    hits=[(p,r) for p,n,r,_ in symbol_rows(before) if n==FN];assert len(hits)==1
    pos,row=hits[0];assert row[1:3]==(ENTRY,24) and row[5]==5;struct.pack_into('>I',expected,pos+8,648)
    h,hr=headers(expected),headers(reference);assert h==hr and expected[:52]==reference[:52] and len(expected)==len(reference)
    old,new=list(symbol_rows(expected)),list(symbol_rows(reference))
    assert Counter(token(n,r) for _,n,r,_ in old)==Counter(token(n,r) for _,n,r,_ in new)
    moved=sum(a[1]!=b[1] for a,b in zip(old,new));definitions=defaultdict(deque)
    for _,n,r,_ in old:definitions[token(n,r)].append(r)
    pool=bytearray(h['.strtab'][5]);covered=bytearray(len(pool));covered[0]=1
    for pos,n,r,_ in new:
        prior=definitions[token(n,r)].popleft();struct.pack_into('>IIIBBH',expected,pos,r[0],*prior[1:])
        encoded=n.encode()+b'\0';start=r[0];assert start+len(encoded)<=len(pool)
        for i,value in enumerate(encoded):assert not covered[start+i] or pool[start+i]==value;pool[start+i]=value;covered[start+i]=1
    assert not any(definitions.values()) and all(covered)
    start=h['.strtab'][4];expected[start:start+len(pool)]=pool
    assert expected==reference,'Unaccounted whole-image delta'
    return bytes(expected),moved
