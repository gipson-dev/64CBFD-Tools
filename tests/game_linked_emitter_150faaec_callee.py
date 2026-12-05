"""Type the existing placeholder; prove and remove unused compiler home stores.

The C body has no address-taking, reads, calls or public effects. Incoming ABI
argument homes are private storage here. This is no recovery/matching credit
for the original 216-word emission service, which remains a placeholder.
"""
from pathlib import Path
import csv,io,json,struct,sys
from tools.experiments import game_linked_emitter_150faaec_match as p
R,O=p.R,p.O
from tools.tests.game_linked_emitter_150faaec_objects import assemble
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
def main():
    owner='generated_121A20';fn='func_150F4570';before=p.O/'callee-before.o';selected=p.O/'callee-selected.o'
    old,oldrefs=p.payload(before,fn);raw,refs=p.payload(selected,fn);words=struct.unpack('>7I',raw)
    assert old==bytes.fromhex('0000102503e0000800000000')and not oldrefs and not refs
    assert words==(0xafa40000,0xafa50004,0xafa60008,0xafa7000c,0x00001025,0x03e00008,0)
    aa,bb=p.parse_object(before)[1],p.parse_object(selected)[1];assert set(aa)==set(bb)
    fixed=[name for name in aa if name!=fn and p.payload(before,name)==p.payload(selected,name)];assert len(fixed)==len(aa)-1
    assert p.normalized_pools(before)==p.normalized_pools(selected)
    # Recover each actual compiler write, rather than deleting an arbitrary prefix.
    homes=[]
    for i,w in enumerate(words[:4]):
        assert w>>26==43 and w>>21&31==29 and w>>16&31==4+i and w&65535==4*i
        homes.append(dict(source_word=i,argument_register=4+i,incoming_home_offset=4*i,width=4))
    assert tuple(words[4:])==struct.unpack('>3I',old)
    base=(p.O/'selected-guards.csv').read_bytes();reader=csv.DictReader(io.StringIO(base.decode()));fields=reader.fieldnames;rows=[]
    for i,w in enumerate(words[:4]):
        row=dict.fromkeys(fields,'');row.update(filename=owner,function=fn,offset=hex(4*i),expected=f'0x{w:08X}',replacement=f'0x{w:08X}',expected_relocations='-',replacement_relocations='-',note='Preserve existing zero-return placeholder while adopting audited ten-word ABI; omit unused private incoming homes',omit='true');rows.append(row)
    stream=io.StringIO(newline='');csv.DictWriter(stream,fields,lineterminator='\n').writerows(rows);rules=p.O/'adoption-guards.csv';assert not rules.exists();rules.write_bytes(base+stream.getvalue().encode())
    master=p.B/'conker/asm/121A20.s';outputs={}
    for phase,obj,guards in [('before',before,p.B/'conker/retail_word_patches.us.csv'),('selected',selected,rules)]:
        for kind in('generic','generated'):
            text=pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',owner,word_patches_path=guards)if kind=='generic'else pg.emit_padded_assembly(obj,master,filename=owner,word_patches_path=guards)
            outputs[phase,kind]=assemble(text,'callee-'+phase+'-'+kind)
    for kind in('generic','generated'):assert outputs['before',kind].read_bytes()==outputs['selected',kind].read_bytes()
    # Complete assembled objects, all labels, all allocatable bytes and metadata
    # are identical; the unnormalized prototype owner itself is not identical.
    assert outputs['before','generated'].read_bytes()==(p.B/'conker/build/src/game/generated_121A20.c.o').read_bytes()
    assert all(alloc_pools(outputs['before',kind])==alloc_pools(outputs['selected',kind])for kind in('generic','generated'))
    source=(p.O/'callee-typed-source.c').read_text();a,b=p.function_span(source,fn);body=source[a:b];assert body.count('return 0;')==1 and body[body.index('{'):].strip()=='{\n    return 0;\n}'
    users=[str(f.relative_to(p.R))for f in(p.R/'conker/src').rglob('*.c')if fn in f.read_text(errors='replace')];assert set(users)<=set(('conker/src/game/generated_121A20.c',p.SRC))and 'conker/src/game/generated_121A20.c'in users
    controls=[]
    for label,field,value in(('home-word','expected','0xAFA40004'),('home-binding','expected_relocations','R_MIPS_HI16:D_80088B2C')):
        bad=[dict(r)for r in rows];bad[0][field]=value;out=io.StringIO(newline='');csv.DictWriter(out,fields,lineterminator='\n').writerows(bad);negative=p.O/('callee-negative-'+label+'.csv');negative.write_bytes(base+out.getvalue().encode())
        for kind in('generic','generated'):
            try:
                if kind=='generic':pc.emit_padded_assembly(selected,p.B/'conker/retail_layout.us.txt',owner,word_patches_path=negative)
                else:pg.emit_padded_assembly(selected,master,filename=owner,word_patches_path=negative)
            except ValueError as ex:assert 'stale'in str(ex);controls.append([label,kind])
            else:raise AssertionError(('Unused-home guard control ineffective',label,kind))
    row=dict(effective_unused_home_guard_controls=controls,callee=fn,argument_words=10,return_type='s32 retained; caller ignores result',private_unused_incoming_home_stores=homes,source_body_has_no_observable_effects=True,other_raw_functions_fixed=len(fixed),both_complete_padded_owners_equal_original_production=True,all_assembled_metadata_and_allocatable_pools_identical=True,other_live_C_callers=[],new_caller='func_150FAAEC; ten-word ABI qualified separately in native/guest/dispatcher screens',new_placeholder_guards=4,emission_service_still_unrecovered=True,callee_matching_credit=0,adoption_guards_sha256=p.sha(rules),source_installed=False)
    (p.O/'callee-ABI-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
