"""Generate guarded projection only after closed proof and execution gates.

The mixed owner's generated-padder reference comes from frozen retail layout
and original ROM words; there is no preserved asm/83300.s slice.
"""
from pathlib import Path
from tools.experiments import game_script_node_dispatch_1509ba04_packet as target_packet
import csv,hashlib,io,json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools import pad_generated_object as generated
sys.modules['pad_generated_object']=generated
from tools import pad_c_object as generic
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows
from tools.tests.game_owner_pool import normalized_pools
from tools.experiments.game_script_node_dispatch_1509ba04_programs import streams, SYMBOLS
FN='func_1509BA04';OWNER='game_C8950'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def assemble(text,obj):
    source=obj.with_suffix('.s');source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr

def metadata():
    layout=generic.load_layout(B/'conker/retail_layout.us.txt',OWNER)
    rom_path=R/'conker/conker.us.bin'
    fingerprints=json.loads((B/'fingerprints.json').read_bytes())
    assert sha(rom_path)==fingerprints['inputs']['conker/conker.us.bin']
    rom=rom_path.read_bytes();lines=['/* Frozen layout and hash-qualified original ROM; generated-padder reference metadata. */']
    for row in layout:
        lines.append('glabel '+row['name'])
        for at in range(row['address'],row['end'],4):
            offset=at-0x15000000+0x2d4b0;word=struct.unpack_from('>I',rom,offset)[0]
            lines.append('/* %X %08X %08X */ .word 0x%08X'%(offset,at,word,word))
    path=O/'retail-owner-reference.s';path.write_bytes(('\n'.join(lines)+'\n').encode())
    first,end,functions,labels=generated.parse_retail_slice(path)
    assert len(layout)==len(functions)==17 and not labels
    assert first==layout[0]['address'] and end==layout[-1]['end']
    assert functions=={r['name']:r['address'] for r in layout}
    return path

def main():
    target_packet.prepare()
    proof=json.loads((O/'commutation-proof.json').read_bytes())
    assert proof['instructionwise_complete_state_equivalence'] and len(proof['effective_controls'])==4
    assert json.loads((O/'guest.json').read_bytes())['executions']==14484
    assert json.loads((O/'faults.json').read_bytes())['access_cut_groups']==937
    native=json.loads((O/'native.json').read_bytes())
    assert native['cases_per_profile']==8736 and len(native['effective_controls'])==7 and len(native['specific_ABI_controls'])==2
    assert json.loads((O/'callers.json').read_bytes())['all_three_known_direct_JAL_routes_exercised']
    streams();reference=metadata()
    text=(O/'original-function.s').read_text();a=text.index('glabel '+FN+'\n')+len('glabel '+FN+'\n');z=text.index('endlabel '+FN,a);body=text[a:z]
    original=O/'independent-original-target.o'
    assemble('.set noat\n.set noreorder\n.text\n.align 2\n.globl '+FN+'\n.type '+FN+',@function\n'+FN+':\n'+body+'\n.size '+FN+',.-'+FN+'\n',original)
    raw,refs=payload(O/'selected-owner.o',FN);truth,desired=payload(original,FN)
    assert len(raw)==len(truth)==412
    assert b''.join(struct.pack('>I',w) for w in bound_blob(truth,desired,SYMBOLS))==(O/'original-function.bin').read_bytes()
    old=(B/'conker/retail_word_patches.us.csv').read_bytes();existing=list(csv.DictReader(io.StringIO(old.decode())))
    assert not any(r['function']==FN for r in existing)
    spec=lambda rr:';'.join(kind+':'+name for kind,name in rr) or '-'
    rows=[]
    for i,(w,t) in enumerate(zip(struct.unpack('>103I',raw),struct.unpack('>103I',truth))):
        before,after=refs.get(i*4,[]),desired.get(i*4,[])
        if w==t and before==after:continue
        rows.append(dict(filename=OWNER,function=FN,offset=hex(i*4),expected=f'0x{w:08X}',replacement=f'0x{t:08X}',
            expected_relocations=spec(before),replacement_relocations=spec(after),
            note='Normalize proved commutative ADDU operand order; all other words and bindings emit directly',
            insert_after='',insert_after_relocations='',omit='false'))
    assert len(rows)==2 and sum(r['expected_relocations']!=r['replacement_relocations'] for r in rows)==0
    data=io.StringIO(newline='');writer=csv.DictWriter(data,fieldnames=list(existing[0]),lineterminator='\r\n' if b'\r\n' in old else '\n');writer.writerows(rows)
    manifest=O/'proposed-guards.csv';manifest.write_bytes(old+data.getvalue().encode())
    (O/'proposed-guard-rows.json').write_bytes((json.dumps(rows,indent=2)+'\n').encode())
    before=O/'before-make/src/game_C8950.c.o.compact';selected=O/'selected-owner.o'
    assert same_functions(before,selected,(FN,))==16 and normalized_pools(before)==normalized_pools(selected)
    work=O/'pad-probe';work.mkdir(exist_ok=True);fingerprints={}
    for phase,obj,guards in [('before',before,B/'conker/retail_word_patches.us.csv'),('proposed',selected,manifest)]:
        for kind in('generic','generated'):
            text=generic.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards) if kind=='generic' else generated.emit_padded_assembly(obj,reference,filename=OWNER,word_patches_path=guards)
            out=work/(phase+'-'+kind+'.o');assemble(text,out);fingerprints[phase+'-'+kind]=sha(out)
            if phase=='before':assert out.read_bytes()==(B/'conker/build/src/game_C8950.c.o').read_bytes()
            else:
                assert same_functions(work/('before-'+kind+'.o'),out,(FN,))==16
                d,rr=payload(out,FN)
                assert len(d)==412 and b''.join(struct.pack('>I',w) for w in bound_blob(d,rr,SYMBOLS))==(O/'original-function.bin').read_bytes()
        assert (work/(phase+'-generic.o')).read_bytes()==(work/(phase+'-generated.o')).read_bytes()
    controls=[]
    for label,key,change in [('stale-word','expected',lambda v:hex(int(v,0)^1)),
        ('stale-binding','expected_relocations',lambda v:'R_MIPS_HI16:D_800D2E4C')]:
        bad=[dict(r) for r in rows]
        index=next(i for i,r in enumerate(bad) if key=='expected' or r[key]=='-')
        bad[index][key]=change(bad[index][key]);s=io.StringIO();w=csv.DictWriter(s,fieldnames=list(existing[0]),lineterminator='\n');w.writerows(bad)
        path=work/(label+'.csv');path.write_bytes(old+s.getvalue().encode())
        for kind in('generic','generated'):
            try:
                if kind=='generic':generic.emit_padded_assembly(selected,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=path)
                else:generated.emit_padded_assembly(selected,reference,filename=OWNER,word_patches_path=path)
            except ValueError as e:
                assert 'stale word patch' in str(e) or 'stale relocations' in str(e)
                controls.append(dict(control=label,padder=kind,rejected=True))
            else:raise AssertionError(('Stale guard accepted',label,kind))
    exports=lambda path:sorted((n,fields[1:]) for _,n,fields,_ in symbol_rows(path.read_bytes()) if fields[3]>>4 and fields[-1] and n)
    old_exports=exports(work/'before-generic.o');new_exports=exports(work/'proposed-generic.o')
    assert len(old_exports)==len(new_exports) and [n for n,_ in old_exports]==[n for n,_ in new_exports]
    for (name,b),(other,a) in zip(old_exports,new_exports):
        assert other==name and (a==b or (name==FN and a[0]==b[0] and b[1]==12 and a[1]==412 and a[2:]==b[2:]))
    caller_rows=[]
    for owner,expected_count in [('game_44C40',6),('game_45B80',16)]:
        results=[]
        for phase in ('before','after'):
            obj=O/(owner+'-'+phase+'-make/src/'+owner+'.c.o.compact')
            text=generic.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',owner,word_patches_path=manifest)
            dest=work/(owner+'-'+phase+'.o');assemble(text,dest)
            assert dest.read_bytes()==(B/('conker/build/src/'+owner+'.c.o')).read_bytes(),(owner,phase)
            results.append(sha(dest))
        assert results[0]==results[1]
        caller_rows.append(dict(owner=owner,all_raw_functions_unchanged=expected_count,whole_padded_object_identical_to_baseline=True,sha256=results[0]))
    (O/'caller-padded.json').write_bytes((json.dumps(caller_rows,indent=2)+'\n').encode())
    q=dict(raw_words=103,retail_words=103,raw_frame=80,retail_frame=80,guard_rows=2,
        frame_or_incoming_home_guards=0,relocation_guard_rows=0,omissions=0,insertions=0,
        all16_raw_and_padded_neighbors_unchanged=True,pools_unchanged=True,
        both_complete_padders_identical=True,exported_definitions_preserved=len(old_exports),
        both_before_owners_equal_frozen=True,both_after_bound_targets_equal_retail=True,
        guard_history_bytes_preserved=True,generated_reference_from_frozen_original_ROM_and_layout=True,
        fingerprints=fingerprints,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
    (O/'pad-probe.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());print(json.dumps(q),flush=True)
if __name__=='__main__':main()
