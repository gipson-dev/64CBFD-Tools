from tools.experiments.game_radial_burst_emitter_151b9cb0_match import *
from collections import Counter,defaultdict,deque
helpers=(B/'tools/experiments/game_composite_preset_150b5a3c_image.py').read_text()
for name in('headers','token'):
    node=next(n for n in ast.parse(helpers).body if isinstance(n,ast.FunctionDef)and n.name==name);exec(compile(ast.get_source_segment(helpers,node),'<qualified-ELF-'+name+'>','exec'),globals())
NEIGHBOR='func_151B9690';ENTRY=0x151B9CB0
def predict(before,reference):
    expected=bytearray(before);original=(O/'original-target.bin').read_bytes();assert len(original)==588
    old,refs=payload(B/('conker/build/'+SOURCE+'.o'),FN);assert old==struct.pack('>3I',0x1025,0x03e00008,0)and not refs
    stores=tuple((43<<26)|(29<<21)|((4+i)<<16)|(i*4)for i in range(4));neighbor=struct.pack('>4I',*stores)+old
    declared=((FN,ENTRY,592,original+bytes(4),588),(NEIGHBOR,0x151B9690,724,neighbor+bytes(724-len(neighbor)),28))
    for name,entry,slot,replacement,size in declared:
        at=elf_slot_offset(before,entry,slot);assert before[at:at+12]==old and not any(before[at+12:at+slot]);assert len(replacement)==slot;expected[at:at+slot]=replacement
        hits=[(p,r)for p,n,r,_ in symbol_rows(before)if n==name];assert len(hits)==1;pos,row=hits[0];assert row[1:3]==(entry,12)and row[5]==5;struct.pack_into('>I',expected,pos+8,size)
    h,hr=headers(expected),headers(reference);assert h==hr and expected[:52]==reference[:52]and len(expected)==len(reference)
    old,new=list(symbol_rows(expected)),list(symbol_rows(reference));assert Counter(token(n,r)for _,n,r,_ in old)==Counter(token(n,r)for _,n,r,_ in new);moved=sum(a[1]!=b[1]for a,b in zip(old,new));definitions=defaultdict(deque)
    for _,n,r,_ in old:definitions[token(n,r)].append(r)
    pool=bytearray(h['.strtab'][5]);covered=bytearray(len(pool));covered[0]=1
    for pos,n,r,_ in new:
        prior=definitions[token(n,r)].popleft();struct.pack_into('>IIIBBH',expected,pos,r[0],*prior[1:]);encoded=n.encode()+b'\0';start=r[0];assert start+len(encoded)<=len(pool)
        for i,v in enumerate(encoded):assert not covered[start+i]or pool[start+i]==v;pool[start+i]=v;covered[start+i]=1
    assert not any(definitions.values())and all(covered);start=h['.strtab'][4];expected[start:start+len(pool)]=pool;assert expected==reference,'Unaccounted whole-image delta';return bytes(expected),moved
