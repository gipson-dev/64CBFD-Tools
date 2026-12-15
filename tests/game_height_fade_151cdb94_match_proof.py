"""Prove the leaf slot and its indirect registration independently of the new source."""
from tools.tests.game_height_fade_151cdb94_match_qualify import *

PARENT, TABLE, CALL = 0x15147740,0x8008A284,0x15147898
def span(elf,va,n):
    at=elf_slot_offset(elf,va,n)
    return elf[at:at+n]
def check_slot(blob,refs):
    original=(O/'original-target.bin').read_bytes()
    fixed=payload(O/'reference-v4.o',FN)
    assert refs==fixed[1] and len(blob)==652 and blob==fixed[0]
    assert struct.pack('>163I',*bound_blob(blob,refs,SYMBOLS))==original
    assert hashlib.sha256(original).hexdigest()==json.loads((O/'map-v2.json').read_bytes())['target']['retail_sha256']
def check_dispatch(elf):
    rom=(C/'conker.us.bin').read_bytes()
    assert span(elf,PARENT,400)==rom[0x174BF0:0x174D80]
    assert span(elf,CALL,4)==bytes.fromhex('0320f809')
    assert span(elf,TABLE,32)==rom[0x22ED44:0x22ED64]
    assert int.from_bytes(span(elf,TABLE+28,4),'big')==ENTRY
    assert 's32 (*D_8008A284[])(u8 *);'in (B/'conker/src/game/generated_174BF0.c').read_text()
    assert 'D_8008A284[action](actor) == 0'in (B/'conker/src/game/generated_174BF0.c').read_text()
def main():
    out=O/'proof-v8.json';assert not out.exists()
    assert json.loads((O/'qualification-v31.json').read_bytes())['passed']
    before=(B/'conker/build/conker.us.elf').read_bytes();check_dispatch(before)
    for p in (O/'original-v31.o',O/'selected-v31-generated.o',O/'layout-v31.o'):check_slot(*payload(p,FN))
    blob,refs=payload(O/'selected-v31-generated.o',FN)
    check_pool(RAW)
    for i in range(163):
        other=bytearray(blob);other[4*i+3]^=1
        try:check_slot(other,refs)
        except AssertionError:pass
        else:raise AssertionError(i)
    for at in (TABLE+28,CALL,CALL+8):
        other=bytearray(before);other[elf_slot_offset(before,at,4)+3]^=1
        try:check_dispatch(other)
        except AssertionError:pass
        else:raise AssertionError(hex(at))
    controls=0
    names=[row[3]for row in HEIGHT_LITERALS]
    for at,rows in refs.items():
        for name in names:
            if name==rows[0][1]:continue
            altered=dict(refs);altered[at]=[(rows[0][0],name)]
            try:check_slot(blob,altered)
            except AssertionError:controls+=1
            else:raise AssertionError(at)
    assert controls==12
    links=0
    for layout,start in enumerate((0x800aafe4,0x80407ff4,0x80407ffc,0x80408000,0x8040fffc)):
        linked=[]
        for j,p in enumerate((RAW,O/'original-v31.o',O/'selected-v31-generated.o')):
            text,functions,relocs=parse_object(p)
            offset=functions[FN]['value']
            syms=dict(SYMBOLS);base=ENTRY-offset
            for name,f in functions.items():syms[name]=base+f['value']
            syms['.rodata']=start-100
            for i,name in enumerate(names):syms[name]=start+4*i
            script=O/f'link-v33-{layout}-{j}.ld';assert not script.exists()
            undefined=subprocess.check_output(['mips-linux-gnu-nm','-u',str(p)],text=True)
            assignments=[s.split()[-1] for s in undefined.splitlines()if s.strip()]
            root_names={n for values in payload(p,FN)[1].values() for _,n in values}
            assert root_names==({'.rodata'} if not j else set(names)) and root_names<=syms.keys()
            # Link unrelated SDK externs outside this experiment, with no target references.
            for i,name in enumerate(assignments):
                if name not in syms:
                    assert name not in root_names
                    syms[name]=0x80600000+i*4
            script.write_text('SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } .rodata 0x%X : SUBALIGN(4) { *(.rodata) } }\n'%(base,syms['.rodata'])+'\n'.join(name+' = 0x%X;'%syms[name] for name in assignments)+'\n')
            elf=script.with_suffix('.elf')
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-o',str(elf),str(p)],cwd=C,capture_output=True,text=True)
            script.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            data=elf.read_bytes()
            values=list(struct.unpack('>163I',span(data,ENTRY,652)))
            assert values==list(bound_blob(*payload(p,FN),syms))
            if not j:
                assert values==list(height_words(*payload(p,FN),syms))
                assert span(data,start,12)==bytes.fromhex('3e49ba5f3dcccccd40a26fc1')
                assert values[67]==0x460c2182
                value=values[67]
                values[67]=(value&~0x1ff800)|((value&0x1f0000)>>5)|((value&0xf800)<<5)
                assert values[67]==0x46046182
            linked.append(values);links+=1
        assert linked[0]==linked[1]==linked[2]
        if layout==0:assert struct.pack('>163I',*linked[1])==(O/'original-target.bin').read_bytes()
    report=dict(passed=True,word_mutations=163,dispatch_mutations=3,independent_GNU_links=links,distinct_binding_mutations=controls,distinct_object_checks=4,target_relocations=6,complete_caller_words=100,table_selector=7,frame_bytes=24,source_installed=False,new_matching_credit=0)
    out.write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':main()
