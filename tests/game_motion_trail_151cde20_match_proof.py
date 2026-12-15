"""Prove the trail slot and its indirect registration independently of the new source."""
from tools.tests.game_motion_trail_151cde20_match_qualify import *

PARENT, TABLE, CALL = 0x15147C4C,0x8008A2A4,0x15147CF8
def span(elf,va,n):
    at=elf_slot_offset(elf,va,n)
    return elf[at:at+n]
def check_slot(blob,refs):
    original=(O/'original-target.bin').read_bytes()
    fixed=payload(O/'reference-v4.o',FN)
    assert refs==fixed[1] and len(blob)==1628 and blob==fixed[0]
    assert struct.pack('>407I',*bound_blob(blob,refs,SYMBOLS))==original
    assert hashlib.sha256(original).hexdigest()==json.loads((O/'map-v2.json').read_bytes())['target']['retail_sha256']
def check_dispatch(elf):
    rom=(C/'conker.us.bin').read_bytes()
    assert span(elf,PARENT,208)==rom[0x1750FC:0x1751CC]
    for va,n in ((0x151D5D60,52),(0x15142E24,102),(0x15142B7C,37),(0x1513F4E4,103),(0x15142FBC,34)):
        pos=va-0x15000000+0x2d4b0
        assert span(elf,va,4*n)==rom[pos:pos+4*n]
    assert span(elf,0x10022ec0,44)==rom[0x22ec0:0x22eec]
    assert span(elf,CALL+4,4)==bytes.fromhex('87a60042')
    assert span(elf,CALL,4)==bytes.fromhex('0320f809')
    assert span(elf,TABLE,76)==rom[0x22ED64:0x22EDB0]
    assert int.from_bytes(span(elf,TABLE+36,4),'big')==ENTRY
    assert 'u8 *(*D_8008A2A4[])(u8 *, u8 *, s16);'in (B/'conker/src/game/generated_174BF0.c').read_text()
    assert 'D_8008A2A4[selector](actor, commands, index)'in (B/'conker/src/game/generated_174BF0.c').read_text()
def main():
    out=O/'proof-v8.json';assert not out.exists()
    assert json.loads((O/'qualification-v31.json').read_bytes())['passed']
    before=(B/'conker/build/conker.us.elf').read_bytes();check_dispatch(before)
    for p in (O/'original-v31.o',O/'selected-v31-generated.o',O/'layout-v31.o'):check_slot(*payload(p,FN))
    blob,refs=payload(O/'selected-v31-generated.o',FN)
    check_pool(RAW)
    for i in range(407):
        other=bytearray(blob);other[4*i+3]^=1
        try:check_slot(other,refs)
        except AssertionError:pass
        else:raise AssertionError(i)
    for at in (TABLE+36,CALL,CALL+4,*(SYMBOLS[name]for name in PROVIDERS)):
        other=bytearray(before);other[elf_slot_offset(before,at,4)+3]^=1
        try:check_dispatch(other)
        except AssertionError:pass
        else:raise AssertionError(hex(at))
    controls=0
    names=PROVIDERS+['D_800AAEE0','D_800DD1D8','D_800DD1E8','D_80090B60','D_800A4AC8','D_800D2C9C']
    for at,rows in refs.items():
        for name in names:
            if name==rows[0][1]:continue
            altered=dict(refs);altered[at]=[(rows[0][0],name)]
            try:check_slot(blob,altered)
            except AssertionError:controls+=1
            else:raise AssertionError(at)
    assert controls==198
    links=0
    for layout,start in enumerate((0x800a4ac8,0x80407ff4,0x80407ffc,0x80408000,0x8040fffc)):
        linked=[]
        for j,p in enumerate((RAW,O/'original-v31.o',O/'selected-v31-generated.o')):
            text,functions,relocs=parse_object(p)
            offset=functions[FN]['value']
            syms=dict(SYMBOLS);base=ENTRY-offset
            for name,f in functions.items():syms[name]=base+f['value']
            syms['.rodata']=0x80700000
            for i,name in enumerate(('D_800AAEE0','D_800DD1D8','D_800DD1E8')):
                if layout:syms[name]=0x80410000+i*0x20000+[0,0x7ffc,0x8000,0x7ff0,0xfffc][layout]
            syms['D_80090B60']=[0x80090b60,0x80507ffc,0x80508000,0x80517ff0,0x8051fffc][layout]
            syms['D_800A4AC8']=start
            syms['D_800D2C9C']=[0x800d2c9c,0x80357ffc,0x80368000,0x80377ff0,0x8038fffc][layout]
            for name in PROVIDERS:syms[name]+=0x1000*layout
            script=O/f'link-v33-{layout}-{j}.ld';assert not script.exists()
            undefined=subprocess.check_output(['mips-linux-gnu-nm','-u',str(p)],text=True)
            assignments=[s.split()[-1] for s in undefined.splitlines()if s.strip()]
            root_names={n for values in payload(p,FN)[1].values() for _,n in values}
            assert root_names==set(names) and root_names<=syms.keys()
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
            n=407 if j else 404
            values=list(struct.unpack('>%dI'%n,span(data,ENTRY,4*n)))
            assert values==list(bound_blob(*payload(p,FN),syms))
            if not j:values=normalize(values)
            linked.append(values);links+=1
        assert linked[0]==linked[1]==linked[2]
        if layout==0:assert struct.pack('>407I',*linked[1])==(O/'original-target.bin').read_bytes()
    report=dict(passed=True,word_mutations=407,dispatch_mutations=9,independent_GNU_links=links,distinct_binding_mutations=controls,distinct_object_checks=4,target_relocations=18,complete_caller_words=52,table_selector=9,frame_bytes=192,helper_words=339,source_installed=False,new_matching_credit=0)
    out.write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':main()
