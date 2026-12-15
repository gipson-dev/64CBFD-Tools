"""Prove the ribbon slot and its indirect registration independently of the new source."""
from tools.tests.game_actor_ribbon_151d014c_match_qualify import *

PARENT, TABLE, CALL = 0x15149490,0x8008A670,0x151494C0
def span(elf,va,n):
    at=elf_slot_offset(elf,va,n)
    return elf[at:at+n]
def check_slot(blob,refs):
    original=(O/'original-target.bin').read_bytes()
    fixed=payload(O/'reference-v4.o',FN)
    assert refs==fixed[1] and len(blob)==1956 and blob==fixed[0]
    assert struct.pack('>489I',*bound_blob(blob,refs,SYMBOLS))==original
    assert hashlib.sha256(original).hexdigest()==json.loads((O/'map-v2.json').read_bytes())['target']['retail_sha256']
def check_dispatch(elf):
    rom=(C/'conker.us.bin').read_bytes()
    assert span(elf,PARENT,80)==rom[0x176940:0x176990]
    for va,n in zip([SYMBOLS[name]for name in PROVIDERS],(52,98,13,37,102,103,56,34,12,104)):
        pos=va-0x15000000+0x2d4b0
        assert span(elf,va,4*n)==rom[pos:pos+4*n]
    assert span(elf,CALL,8)==bytes.fromhex('0320f80900000000')
    assert span(elf,TABLE+16,4)==rom[0x22f140:0x22f144]==struct.pack('>I',ENTRY)
    assert span(elf,0x800ab050,28)==rom[0x24fb10:0x24fb2c]
    assert 'D_8008A670[idx](arg0, arg1, arg2)'in (B/'conker/src/game/done/game_1765E0.c').read_text()
def main():
    out=O/'proof-v8.json';assert not out.exists()
    assert json.loads((O/'qualification-v31.json').read_bytes())['passed']
    before=(B/'conker/build/conker.us.elf').read_bytes();check_dispatch(before)
    for p in (O/'original-v31.o',O/'selected-v31-generated.o',O/'layout-v31.o'):check_slot(*payload(p,FN))
    blob,refs=payload(O/'selected-v31-generated.o',FN)
    check_pool(RAW)
    for i in range(489):
        other=bytearray(blob);other[4*i+3]^=1
        try:check_slot(other,refs)
        except AssertionError:pass
        else:raise AssertionError(i)
    for at in (TABLE+16,CALL,CALL+4,0x800ab050,*(SYMBOLS[name]for name in PROVIDERS)):
        other=bytearray(before);other[elf_slot_offset(before,at,4)+3]^=1
        try:check_dispatch(other)
        except AssertionError:pass
        else:raise AssertionError(hex(at))
    controls=0
    floats=['D_%08X'%(0x800ab050+i*4)for i in range(7)]
    names=PROVIDERS+['D_800AAF5C','D_800AAF74','D_800AAF80','D_80091154','D_800A4AC8','D_800D2C9C']+floats
    for at,rows in refs.items():
        for name in names:
            if name==rows[0][1]:continue
            altered=dict(refs);altered[at]=[(rows[0][0],name)]
            try:check_slot(blob,altered)
            except AssertionError:controls+=1
            else:raise AssertionError(at)
    assert controls==836
    links=0
    for layout,start in enumerate((0x800a4ac8,0x80407ff4,0x80407ffc,0x80408000,0x8040fffc)):
        linked=[]
        for j,p in enumerate((RAW,O/'original-v31.o',O/'selected-v31-generated.o')):
            text,functions,relocs=parse_object(p)
            offset=functions[FN]['value']
            syms=dict(SYMBOLS);base=ENTRY-offset
            for name,f in functions.items():syms[name]=base+f['value']
            syms['.rodata']=[0x80700000,0x80707f50,0x80707f60,0x80707f58,0x8070ff60][layout]
            if layout:
                for i,name in enumerate(names[len(PROVIDERS):]):
                    syms[name]=0x80410000+i*0x20000+([0x7ffc,0x8000,0x7ff0,0xfffc][(layout+i)%4])
            syms['D_800A4AC8']=start
            for name in PROVIDERS:syms[name]+=0x1000*layout
            script=O/f'link-v33-{layout}-{j}.ld';assert not script.exists()
            undefined=subprocess.check_output(['mips-linux-gnu-nm','-u',str(p)],text=True)
            assignments=[s.split()[-1] for s in undefined.splitlines()if s.strip()]
            root_names={n for values in payload(p,FN)[1].values() for _,n in values}
            assert root_names==(set(names) if j else (set(names)-set(floats))|{'.rodata'}) and root_names<=syms.keys()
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
            n=489
            values=list(struct.unpack('>%dI'%n,span(data,ENTRY,4*n)))
            if j:assert values==list(bound_blob(*payload(p,FN),syms))
            else:
                # Raw GNU links use actual compact bytes. Verify their
                # LO addends and signed carry before comparing symbol slots.
                target=list(ribbon_words(*payload(p,FN),syms))
                for k,(hi,lo,add) in enumerate(LITERALS):
                    addr=syms['.rodata']+add
                    assert (values[hi]&65535)==((addr+32768)>>16)&65535 and (values[lo]&65535)==addr&65535
                    assert span(data,addr,4)==span(before,0x800ab050+4*k,4)
                    for pos in (hi,lo):
                        assert values[pos]>>16==target[pos]>>16
                        values[pos]=target[pos]
                assert values==target
                values=normalize(values)
            linked.append(values);links+=1
        assert linked[0]==linked[1]==linked[2]
        if layout==0:assert struct.pack('>489I',*linked[1])==(O/'original-target.bin').read_bytes()
    report=dict(passed=True,word_mutations=489,dispatch_mutations=14,independent_GNU_links=links,distinct_binding_mutations=controls,distinct_object_checks=4,target_relocations=38,complete_caller_words=20,table_selector=4,frame_bytes=328,helper_words=611,source_installed=False,new_matching_credit=0)
    out.write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':main()
