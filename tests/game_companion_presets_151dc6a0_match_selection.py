"""Emit only the proven 33-position schedule permutation and compare full owners."""
from tools.experiments.game_companion_presets_151dc6a0_match import *
from tools import pad_generated_object as pg,pad_c_object as pc
from tools.tests.game_companion_presets_151dc6a0_match_transfer import valid_order
import io
RAW=O/'candidate-v20-owner.o';ORIGINAL=O/'original-v6.o';GUARDS=O/'guards-v9.csv'
ORDER={int(i):j for i,j in json.loads((O/'order-v6.json').read_bytes())['order'].items()}
def transfer(words,refs):
    assert len(words)==135 and words[0]==0x27bdff80
    order=tuple(ORDER.get(i,i) for i in range(135));valid_order(words,order)
    return tuple(words[j] for j in order),{i*4:refs[j*4] for i,j in enumerate(order) if j*4 in refs}
def assemble(text,label):
    p=O/(label+'.s');obj=O/(label+'.o');assert not p.exists() and not obj.exists();p.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-march=vr4300','-mabi=32','-I',str(C/'include'),'-o',str(obj),str(p)],capture_output=True,text=True)
    assert q.returncode==0,q.stderr;return obj
def spec(refs):return ';'.join(kind+':'+name for kind,name in refs) if refs else '-'
def main():
    dest=O/'normalization-v9.json';assert not dest.exists() and not GUARDS.exists()
    assert json.loads((O/'dependency-proof-v7.json').read_bytes())['passed']
    a,ar=payload(RAW,FN);b,br=payload(ORIGINAL,FN);aw,bw=struct.unpack('>135I',a),struct.unpack('>135I',b)
    out,rr=transfer(aw,ar);assert out==bw and rr==br
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())))
    text=io.StringIO(newline='');writer=csv.DictWriter(text,fieldnames=fields,lineterminator='\r\n' if head.endswith(b'\r\n') else '\n');count=0
    for i,(x,y) in enumerate(zip(aw,out)):
        if x==y and ar.get(i*4,[])==rr.get(i*4,[]):continue
        writer.writerow(dict(filename=OWNER,function=FN,offset=hex(i*4),expected=hex(x),replacement=hex(y),
            expected_relocations=spec(ar.get(i*4,[])),replacement_relocations=spec(rr.get(i*4,[])),
            note='Normalize proven companion preset independent setup schedule',insert_after='',insert_after_relocations='',omit='false'));count+=1
    assert count==33
    (O/'guard-suffix-v9.csv').write_bytes(text.getvalue().encode());GUARDS.write_bytes(head+text.getvalue().encode())
    normal=assemble(pg.emit_padded_assembly(RAW,B/'conker/asm/209B50.s',word_patches_path=GUARDS,filename=OWNER),'normalized-v9')
    original=assemble(pg.emit_padded_assembly(O/'baseline-v2-owner.o',B/'conker/asm/209B50.s',
        function_objects={FN:ORIGINAL},word_patches_path=B/'conker/retail_word_patches.us.csv',filename=OWNER),'original-substitution-v9')
    generic=assemble(pc.emit_padded_assembly(RAW,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=GUARDS),'generic-route-v9')
    assert normal.read_bytes()==original.read_bytes()==generic.read_bytes()
    assert payload(normal,FN)==payload(ORIGINAL,FN)
    assert same_functions(O/'baseline-v2-owner.o',RAW,(FN,))==2
    assert normalized_pools(O/'baseline-v2-owner.o')==normalized_pools(RAW)
    assert same_functions(B/('conker/build/'+SOURCE+'.o'),normal,(FN,))==2
    assert normalized_pools(B/('conker/build/'+SOURCE+'.o'))==normalized_pools(normal)
    controls=0
    for i in range(135):
        bad=list(aw);bad[i]^=1
        try:mutated,refs=transfer(tuple(bad),ar);assert mutated==bw and refs==br
        except AssertionError:controls+=1
        else:raise AssertionError(('Ineffective source-word control',i))
    report=dict(passed=True,raw_words=135,retail_words=135,layout_words=135,trailing_alignment_words=0,
        raw_frame=128,retail_frame=128,direct_words=102,guard_rows=33,schedule_positions=33,
        insertions=0,omissions=0,GP_renames=0,FP_renames=0,private_object_relocations=0,
        all_source_instructions_retained_once=True,ordered_memory_accesses_preserved=True,
        effective_source_word_controls=controls,dependency_proof='dependency-proof-v7.json',
        full_generated_generic_and_original_substitution_containers_byte_identical=True,
        raw_and_padded_neighbors_fixed=2,prior_owner_guards=0,pools_fixed=True,
        all_private_homes_preserved=True,RNG_homes=['SP+0x2C','SP+0x30'],descriptor_home='SP+0x38',
        independent_interfaces_guest_native_callers_object_controls_images_and_production_still_required=True,
        source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
