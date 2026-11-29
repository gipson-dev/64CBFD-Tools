"""Private proposed guards and both complete padders after semantic proofs."""
from pathlib import Path
from tools.experiments import game_coordinate_bounds_update_15039ed0_packet as target_packet
import csv,hashlib,io,json,struct,subprocess,sys
root=target_packet.ROOT;out=target_packet.OUT;baseline=out/'baseline'
from tools.experiments.game_coordinate_bounds_update_15039ed0_projection import CONFIG, OBJECT, project
from tools import pad_c_object as generic,pad_generated_object as generated
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.experiments.game_coordinate_bounds_update_15039ed0_labels import restore
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    target_packet.prepare()
    proof=json.loads((out/'pair-symbolic-proof.json').read_bytes())
    assert proof['total_terminal_pair_comparisons']==552 and len(proof['effective_controls'])==6
    native=json.loads((out/'native-pair-probe.json').read_bytes());assert native['cases_per_profile']==1499 and len(native['effective_controls'])==10
    assert len(json.loads((out/'native-pair-ABI.json').read_bytes())['effective_controls'])==3
    assert json.loads((out/'guest-pair-probe.json').read_bytes())['executions']==5424
    assert sha(out/'selected-source.c')==native['source_sha256']
    old=(baseline/'conker/retail_word_patches.us.csv').read_bytes();existing=list(csv.DictReader(io.StringIO(old.decode())));rows=[];counts={}
    for fn,(count,first,last,carrier)in CONFIG.items():
        assert not any(r['function']==fn for r in existing)
        blob,refs=payload(OBJECT,fn);words=struct.unpack('>'+str(len(blob)//4)+'I',blob);projection=project(fn)
        truth=struct.unpack('>'+str(count)+'I',(out/(fn+'-original.bin')).read_bytes());emitted=0;direct=0;guards=0
        for i,w in enumerate(words):
            omit=i in(first,last);relocations=refs.get(i*4,[])
            if omit:assert not relocations;replacement=w
            else:
                if relocations:assert i==emitted and projection['raw_words_bound'][i]==truth[emitted]
                replacement=truth[emitted]
            if omit or(not relocations and w!=replacement):
                rows.append(dict(filename='generated_64120',function=fn,offset=hex(i*4),expected=f'0x{w:08X}',replacement=f'0x{replacement:08X}',expected_relocations='-',replacement_relocations='-',note='Normalize proved redundant return traffic FP allocation and independent load/home schedules',insert_after='',insert_after_relocations='',omit='true'if omit else'false'));guards+=1
            elif not omit:direct+=1
            if not omit:emitted+=1
        assert emitted==count
        counts[fn]=dict(raw_words=len(words),retail_words=count,frame=(-words[0])&65535,guard_rows=guards,omissions=2,insertions=0,mapped_direct_bound_words=direct,frame_guards=0)
    data=io.StringIO(newline='');writer=csv.DictWriter(data,fieldnames=list(existing[0]),lineterminator='\r\n'if b'\r\n'in old else'\n');writer.writerows(rows)
    guards_path=out/'proposed-guards.csv';guards_path.write_bytes(old+data.getvalue().encode());assert guards_path.read_bytes().startswith(old)
    (out/'proposed-guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n')
    before=out/'before-make/src/game/generated_64120.c.o.compact';work=out/'pair-pad-probe';work.mkdir(exist_ok=True);fingerprints={}
    assert same_functions(before,OBJECT,tuple(CONFIG))==17 and normalized_pools(before)==normalized_pools(OBJECT)
    for phase,obj,manifest in [('before',before,baseline/'conker/retail_word_patches.us.csv'),('proposed',OBJECT,guards_path)]:
        for kind in('generic','generated'):
            text=generic.emit_padded_assembly(obj,baseline/'conker/retail_layout.us.txt','generated_64120',word_patches_path=manifest)if kind=='generic'else generated.emit_padded_assembly(obj,baseline/'conker/asm/64120.s',filename='generated_64120',word_patches_path=manifest)
            if kind=='generic':text=restore(text,baseline/'conker/build/src/game/generated_64120.c.o')
            source=work/(phase+'-'+kind+'.s');target=source.with_suffix('.o');source.write_text(text)
            result=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(target),str(source)],cwd=root,capture_output=True,text=True)
            assert result.returncode==0 and not(result.stdout or result.stderr),result.stderr
            fingerprints[phase+'-'+kind]=sha(target)
            if phase=='before':assert target.read_bytes()==(baseline/'conker/build/src/game/generated_64120.c.o').read_bytes()
            else:
                assert same_functions(work/('before-'+kind+'.o'),target,tuple(CONFIG))==17
                for fn in CONFIG:
                    blob,refs=payload(target,fn);symbols={name:int(name.rsplit('_',1)[1],16)for entries in refs.values()for _,name in entries}
                    assert bytes().join(struct.pack('>I',w)for w in bound_blob(blob,refs,symbols))==(out/(fn+'-original.bin')).read_bytes(),fn
        assert (work/(phase+'-generic.o')).read_bytes()==(work/(phase+'-generated.o')).read_bytes()
    controls=[]
    for fn in CONFIG:
        changed=[dict(r)for r in rows];row=next(r for r in changed if r['function']==fn);row['expected']=hex(int(row['expected'],16)^1)
        data=io.StringIO(newline='');writer=csv.DictWriter(data,fieldnames=list(existing[0]),lineterminator='\n');writer.writerows(changed)
        corrupt=work/(fn+'-bad-word.csv');corrupt.write_bytes(old+data.getvalue().encode())
        for kind in('generic','generated'):
            try:
                if kind=='generic':generic.emit_padded_assembly(OBJECT,baseline/'conker/retail_layout.us.txt','generated_64120',word_patches_path=corrupt)
                else:generated.emit_padded_assembly(OBJECT,baseline/'conker/asm/64120.s',filename='generated_64120',word_patches_path=corrupt)
            except ValueError as error:assert 'stale word patch'in str(error);controls.append(dict(function=fn,padder=kind,rejected=True))
            else:raise AssertionError('Stale expected word accepted')
    q=dict(functions=counts,total_guard_rows=len(rows),total_omissions=4,insertions=0,frame_guards=0,
           both_before_padders_equal_frozen=True,both_proposed_complete_padders_equal=True,
           both_bound_complete_functions_equal_retail=True,all17_raw_and_padded_neighbors_unchanged=True,pools_unchanged=True,
           guard_history_bytes_preserved=True,fingerprints=fingerprints,effective_stale_word_controls=controls,
           generic_frozen_export_label_adapter_required=True,exported_labels_preserved=49,
           source_installed=target_packet.installed(),matching_credit=0,production_acceptance_pending=True)
    (out/'pair-padder-probe.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
