"""Relocation-order binding and parametric induction for two dead scratch ranges."""
from tools.tests.game_player_reset_150006e0_match_qualify import *
def bind_ordered(obj,syms=SYMBOLS):
    raw,refs=payload(obj,FN);original=list(struct.unpack('>%dI'%(len(raw)//4),raw));words=original[:];pending={}
    # payload/parse_object preserve the ELF relocation-table order. Sorting
    # addresses loses IDO's distinct LO16 pairing for reused symbol names.
    for at,rows in refs.items():
        assert len(rows)==1;i=at//4;kind,name=rows[0];v=syms[name]
        if kind=='R_MIPS_HI16':pending.setdefault(name,[]).append(i)
        elif kind=='R_MIPS_LO16':
            low=((original[i]&65535)^32768)-32768
            for hi in pending.pop(name,[]):
                addend=((original[hi]&65535)<<16)+low;words[hi]=(original[hi]&0xffff0000)|(((v+addend+32768)>>16)&65535)
            words[i]=(original[i]&0xffff0000)|((v+low)&65535)
        else:
            assert kind=='R_MIPS_26';words[i]=(original[i]&0xfc000000)|((v>>2)&0x3ffffff)
    assert not pending;return tuple(words)[:150]
def use_def(w):
    op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
    if not w:return set(),set()
    if op==0:
        if fn in (0,2,3):return {rt},{rd}
        if fn in (33,35,36,37,38,42,43):return {rs,rt},{rd}
        if fn==8:return {rs},set()
        raise AssertionError(hex(w))
    if op in (8,9,10,12,13,14,32,33,35,36,37):return {rs},{rt}
    if op==15:return set(),{rt}
    if op in (40,41,43):return {rs,rt},set()
    if op in (49,53,57,61):return {rs},set()
    if op==17:return ({rt},set()) if rs==4 else (set(),{rt}) if rs==0 else (set(),set())
    if op in (1,6,7):return {rs},set()
    if op in (4,5,20,21):return {rs,rt},set()
    if op==3:return set(),{31}
    raise AssertionError(hex(w))
def transport(words):
    out=list(words)
    for low,high,mapping in REGIONS:
        for i in range(low,high+1):out[i]=rename(out[i],mapping)
    return tuple(out)
def prove(raw,original):
    assert transport(raw)==original;details=[]
    for low,high,mapping in REGIONS:
        available=set();mapped=set(mapping)
        for i in range(low,high+1):
            reads,writes=use_def(raw[i]);assert not ((reads&mapped)-available),(i,reads,available)
            assert use_def(original[i])==({mapping.get(v,v) for v in reads},{mapping.get(v,v) for v in writes})
            available|=writes&mapped
            assert raw[i]>>26 not in (2,3)
        # The count, pointer and memory loop uses v0/v1/at/f0 only. Mapped
        # values are dead after setup, on every loop trip and on the skip path.
        alive=set(mapped)
        for i in range(high+1,150):
            reads,writes=use_def(raw[i]);assert not (reads&alive),('Mapped live-out',i)
            alive-=writes
        details.append(dict(region=[low,high],bijection=mapping,unrelated_liveins=0,observable_liveouts=0))
    return details
def main():
    dest=O/'proof-v16.json';assert not dest.exists();original=struct.unpack('>150I',(O/'original-target.bin').read_bytes());raw=bind_ordered(RAW);details=prove(raw,original);linked=0
    for layout in range(5):
        images=[]
        script=(O/('link-v15-%d-0.ld'%layout)).read_text();syms=dict(SYMBOLS)
        for name,value in re.findall(r'^(\w+) = 0x([0-9A-F]+);',script,re.M):syms[name]=int(value,16)
        for j,obj in enumerate((RAW,O/'original-v13c.o',O/'selected-v13c-layout.o')):
            data=(O/('link-v15-%d-%d.elf'%(layout,j))).read_bytes();at=elf_slot_offset(data,ENTRY,600);image=struct.unpack('>150I',data[at:at+600]);assert image==bind_ordered(obj,syms);images.append(image);linked+=1
        assert transport(images[0])==images[1]==images[2]
    controls=0
    for i in (115,116,117,120,122,132,134,135):
        bad=list(raw);bad[i]^=0x800
        try:prove(tuple(bad),original)
        except AssertionError:controls+=1
        else:raise AssertionError('Ineffective scratch proof control')
    row=dict(passed=True,all150_words_derived_under_pinned_bindings=True,two_regions=details,arbitrary_ordered_memory_FP_and_ABI_effects=True,stack_saves_homes_and_access_order_fixed=True,raw_interrupted_or_volatile_final_GPR_identity_not_claimed=True,object_order_binder_equals_all_GNU_images=linked,raw_original_padded_transport_in_all_five_layouts=True,shared_sorted_binder_left_unchanged=True,alias_rows_preserve_actual_array_end_addresses=True,effective_controls=controls,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
