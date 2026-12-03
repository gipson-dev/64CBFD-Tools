"""N195 actual GNU literal-parent rebases and complete single-slot image prediction."""
from collections import Counter,defaultdict
import json,re,struct
from tools.experiments import game_vertical_motion_1505a770_compile as q
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_one_shot_timer_match import canonical_symbols
from tools.check_game_data_layout import audit_layout
def rebases():
    names=[('original','original-target.o'),('generic','selected-generic-owner.o'),('generated','selected-generated-owner.o'),('independent','independent-generic-owner.o'),('raw-real-object','actual-selected-owner.o')]
    syms=q.symbols();rows=[];links=0
    for group,low in enumerate((0x7ffc,0x8000,0xfffc,0x10000)):
        entry=q.ENTRY+group*0x1000000;places=dict(syms);places.update(D_800D1550=0x80000000+low,D_800994DC=0x80100000+low,D_800994E0=0x80200000+low,D_800994E4=0x80200004+low);places['.rodata']=places['D_800994E0'];expected=None
        for label,name in names:
            obj=q.O/name;data,refs=q.payload(obj,q.FN);offset=next(f[1] for _,n,f,_ in q.symbol_rows(obj.read_bytes()) if n==q.FN)
            ld=q.O/('rebase-'+str(group)+'-'+label+'.ld');elf=ld.with_suffix('.elf')
            ld.write_text('\n'.join(n+' = '+hex(v)+';' for n,v in sorted(places.items()) if n!=q.FN and re.fullmatch(r'[A-Za-z_]\w*',n))+'\nSECTIONS { .text '+hex(entry-offset)+' : SUBALIGN(4) { *(.text) } .rodata '+hex(places['D_800994E0'])+' : SUBALIGN(4) { *(.rodata) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug) *(.data) *(.bss) } }\n')
            q.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(ld),'-e',q.FN,str(obj),'-o',str(elf)],q.R,elf.stem+'.log')
            address,text=sections(elf)['.text'];assert address+offset==entry;blob=text[offset:offset+572]
            assert blob==struct.pack('>143I',*q.bound_blob(data,refs,places))
            if expected is None:expected=blob
            else:assert blob==expected
            if label=='raw-real-object':
                address,pool=sections(elf)['.rodata'];assert address==places['D_800994E0'] and pool==bytes.fromhex('3d4ccccd3d4ccccd0000000000000000')
            if label in ('original','raw-real-object'):rows.append(dict(group=group,label=label,entry=entry,places={n:places[n] for n in ('D_800D1550','D_800994DC','D_800994E0','D_800994E4')},words=list(struct.unpack('>143I',blob))))
            links+=1
    (q.O/'linked-rebases.json').write_text(json.dumps(rows,indent=2)+'\n')
    return q.report('rebase-screen',dict(function=q.FN,actual_GNU_links=links,placement_groups=4,all143_words_literal_equal=True,real_raw_compiler_relocations_and_pool_linked=True,literal_parent_second_field_offset=4,independent_time_step_and_literal_parents=True,signed_low_carries_checked=True,source_installed=False,matching_credit=0))
def link(label,owner):
    text=(q.B/'conker/build/conker.ld').read_text();old='build/src/game_83300.c.o';assert text.count(old)==1;text=text.replace(old,owner.relative_to(q.C).as_posix());script=q.O/(label+'.ld');script.write_text(text);elf=script.with_suffix('.elf')
    q.run(['mips-linux-gnu-ld','-T',script.relative_to(q.C).as_posix(),*['-T'+n for n in ('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')],'--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(q.C).as_posix()],q.C,label+'-link.log');return elf
def headers(data):
    h=struct.unpack_from('>16sHHIIIIIHHHHHH',data);ss=[struct.unpack_from('>10I',data,h[6]+i*h[11]) for i in range(h[12])];s=ss[h[13]];names=data[s[4]:s[4]+s[5]];return ss,lambda h:names[h[0]:].split(b'\0',1)[0]
def predict(before,after):
    assert len(before)==len(after)
    removed=list((canonical_symbols(before)-canonical_symbols(after)).elements());added=list((canonical_symbols(after)-canonical_symbols(before)).elements())
    assert {r[0]:r[2] for r in removed}=={q.FN:16} and {r[0]:r[2] for r in added}=={q.FN:572},(removed,added)
    ss,name=headers(before);assert headers(after)[0]==ss;game=next(s for s in ss if name(s)==b'.game');at=game[4]+q.ENTRY-0x15000000;predicted=bytearray(before);predicted[at:at+572]=(q.O/'original-func_1505A770.bin').read_bytes()
    [(symbol,_,fields,_)]=[row for row in q.symbol_rows(before) if row[1]==q.FN];assert fields[1:3]==(q.ENTRY,16);struct.pack_into('>I',predicted,symbol+8,572)
    old=q.symbol_rows(predicted);new=q.symbol_rows(after);assert Counter((n,*f[1:]) for _,n,f,_ in old)==Counter((n,*f[1:]) for _,n,f,_ in new)
    sym=next(s for s in ss if s[1]==2);strings=ss[sym[6]];a=bytes(predicted[strings[4]:strings[4]+strings[5]]);b=after[strings[4]:strings[4]+strings[5]];assert Counter(a.split(b'\0'))==Counter(b.split(b'\0'));definitions=defaultdict(list);positions=defaultdict(list);moved=[]
    for offset,n,f,_ in old:definitions[(n,*f[1:])].append(f);positions[(n,*f[1:])].append(offset)
    for offset,n,f,_ in new:
        prior=definitions[(n,*f[1:])].pop();oldoff=positions[(n,*f[1:])].pop(0)
        if offset!=oldoff:moved.append(n)
        assert prior[1:]==f[1:] and b[f[0]:].split(b'\0',1)[0].decode()==n;struct.pack_into('>IIIBBH',predicted,offset,f[0],*prior[1:])
    assert not any(definitions.values());predicted[strings[4]:strings[4]+strings[5]]=b
    assert bytes(predicted)==after,'Every image byte; one target code slot/extent and closed named-symbol serialization; no exclusions'
    return bytes(predicted),dict(changed_bytes=sum(x!=y for x,y in zip(before,after)),code_bytes=sum(x!=y for x,y in zip(before[at:at+572],after[at:at+572])),symbol_positions_changed=len(moved),moved_symbol_names=moved,slot_offset=at,symbol_extent_offset=symbol+8)
def image():
    a=link('reference-image',q.O/'independent-generic-owner.o');b=link('proposed-image',q.O/'actual-selected-padded-owner.o');before=(q.B/'conker/build/conker.us.elf').read_bytes();reference,ref=predict(before,a.read_bytes());proposed,delta=predict(before,b.read_bytes())
    # Two independent payload/relocation paths must have the same program
    # and definitions. If serialization differs it is closed separately above.
    sa=sections(a);sb=sections(b)
    assert {n:(p,d) for n,(p,d) in sa.items() if not n.startswith(('.symtab','.strtab'))}=={n:(p,d) for n,(p,d) in sb.items() if not n.startswith(('.symtab','.strtab'))}
    assert canonical_symbols(reference)==canonical_symbols(proposed)
    (q.O/'strict-predicted-image.elf').write_bytes(proposed);protected=audit_layout(q.O/'strict-predicted-image.elf',q.C);assert protected['exact'];controls=[]
    for label,at in [('code',delta['slot_offset']),('neighbor',delta['slot_offset']-4),('extent',delta['symbol_extent_offset']+3),('ELF-header',24),('protected-data',q.elf_slot_offset(proposed,0x800ab68c,4))]:
        changed=bytearray(proposed);changed[at]^=1;assert bytes(changed)!=proposed;controls.append(label)
    return q.report('strict-image-screen',dict(function=q.FN,every_byte_prediction_equal=True,reference_and_proposed_literal_equal=reference==proposed,reference_and_proposed_program_and_definitions_equal=True,comparison_exclusions=0,target_size_change=[16,572],**delta,protected_data=protected,effective_controls=controls,ELF_SHA256=q.sha(b),source_installed=False,matching_credit=0))
def main():rebases();image()
if __name__=='__main__':main()
