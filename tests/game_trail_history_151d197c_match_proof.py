"""Prove the leaf slot and its indirect registration independently of the new source."""
from tools.tests.game_trail_history_151d197c_match_qualify import *

PARENT, TABLE, CALL = 0x15147740,0x8008A284,0x15147898
def span(elf,va,n):
    at=elf_slot_offset(elf,va,n)
    return elf[at:at+n]
def check_slot(blob,refs):
    original=(O/'original-target.bin').read_bytes()
    assert not refs and len(blob)==796 and blob==original
    assert hashlib.sha256(blob).hexdigest()==json.loads((O/'map-v2.json').read_bytes())['target']['retail_sha256']
def check_dispatch(elf):
    rom=(C/'conker.us.bin').read_bytes()
    assert span(elf,PARENT,400)==rom[0x174BF0:0x174D80]
    assert span(elf,CALL,4)==bytes.fromhex('0320f809')
    assert span(elf,TABLE,32)==rom[0x22ED44:0x22ED64]
    assert int.from_bytes(span(elf,TABLE+24,4),'big')==ENTRY
    assert 's32 (*D_8008A284[])(u8 *);'in (B/'conker/src/game/generated_174BF0.c').read_text()
    assert 'D_8008A284[action](actor) == 0'in (B/'conker/src/game/generated_174BF0.c').read_text()
def main():
    out=O/'proof-v8.json';assert not out.exists()
    assert json.loads((O/'qualification-v31.json').read_bytes())['passed']
    for p in (RAW,O/'original-v31.o',O/'selected-v31-generated.o',O/'layout-v31.o'):check_slot(*payload(p,FN))
    blob,refs=payload(RAW,FN)
    before=(B/'conker/build/conker.us.elf').read_bytes()
    check_dispatch(before)
    failures=0
    for i in range(199):
        other=bytearray(blob);other[4*i+3]^=1
        try:check_slot(other,refs)
        except AssertionError:failures+=1
        else:raise AssertionError(i)
    assert failures==199
    for at in (TABLE+24,CALL,CALL+8):
        other=bytearray(before);other[elf_slot_offset(before,at,4)+3]^=1
        try:check_dispatch(other)
        except AssertionError:pass
        else:raise AssertionError(hex(at))
    # No external references. Link the original standalone function at distinct VAs.
    for i,va in enumerate((ENTRY,0x15288040,0x15307ff0,0x80400000,0x80550230)):
        p=O/f'leaf-{i}.elf';assert not p.exists()
        ld=O/f'leaf-{i}.ld';ld.write_text('SECTIONS { .text '+hex(va)+' : SUBALIGN(4) { *(.text) } }\n')
        q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(ld),'-e',FN,'-o',str(p),str(O/'original-v31.o')],capture_output=True)
        assert not q.returncode and not q.stderr,q.stderr
        e=p.read_bytes()
        assert [r[1]for _,n,r,_ in symbol_rows(e) if n==FN]==[va]
        assert span(e,va,len(blob))==blob
    report=dict(passed=True,word_mutations=failures,dispatch_mutations=3,independent_GNU_links=5,distinct_object_checks=4,target_relocations=0,complete_caller_words=100,table_selector=6,frame_bytes=72,source_installed=False,new_matching_credit=0)
    out.write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':main()
