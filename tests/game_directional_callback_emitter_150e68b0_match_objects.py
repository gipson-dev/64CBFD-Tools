"""Prove the two EQ.S operand swaps and both complete owner padding routes."""
from tools.experiments.game_directional_callback_emitter_150e68b0_match import *
from tools import pad_generated_object as pg,pad_c_object as pc
import io,math

SELECTED=O/'candidate-v16.c';RAW=O/'candidate-v16-owner.o';BASE=O/'baseline-v2-owner.o';ENTRY=0x150E68B0

def assemble(text,label):
    p=O/(label+'.s');obj=p.with_suffix('.o');assert not p.exists()and not obj.exists();p.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',relative(obj),relative(p)],cwd=C,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr
    return obj

def cmp_s(a,b):
    # C.EQ.S has a symmetric ordered equality result and invalid-input set.
    nan=lambda x:(x&0x7FFFFFFF)>0x7F800000
    signaling=lambda x:nan(x)and not(x&0x400000)
    eq=not(nan(a)or nan(b))and(a==b or(a&0x7FFFFFFF==0 and b&0x7FFFFFFF==0))
    return eq,signaling(a)or signaling(b)

def main():
    dest=O/'objects-v17.json';assert not dest.exists()
    original=assemble((O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v17')
    data,refs=payload(RAW,FN);truth,bindings=payload(original,FN)
    a,b=struct.unpack('>181I',data),struct.unpack('>181I',truth)
    assert tuple(bound_blob(truth,bindings,SYMBOLS))==struct.unpack('>181I',(O/'original-target.bin').read_bytes())
    assert refs==bindings and len(a)==len(b)==181
    diffs={i:(x,y)for i,(x,y)in enumerate(zip(a,b))if x!=y}
    assert diffs=={79:(0x46006032,0x460C0032),86:(0x46086032,0x460C4032)},diffs
    for i,(x,y)in diffs.items():
        assert x>>21==y>>21==560 and x&63==y&63==50
        assert (x>>16&31,x>>11&31)==(y>>11&31,y>>16&31)
        assert x&~((31<<16)|(31<<11))==y&~((31<<16)|(31<<11))
    classes=[0,0x80000000,1,0x80000001,0x7FFFFF,0x807FFFFF,0x800000,0x80800000,0x3F800000,0xBF800000,0x7F7FFFFF,0xFF7FFFFF,0x7F800000,0xFF800000,0x7FC00000,0xFFC12345,0x7F800001,0xFF800001]
    for x in classes:
        for y in classes:assert cmp_s(x,y)==cmp_s(y,x)
    # The general proof is the symmetry of the boolean formula, independent of
    # these class representatives. No FP arithmetic, branch or access changes.
    assert same_functions(BASE,RAW,(FN,))==28 and normalized_pools(BASE)==normalized_pools(RAW)
    text=SELECTED.read_text();before=(B/('conker/'+SOURCE)).read_text()
    assert text.count('void func_150E6ED8(f32 *arg0)')==1 and before.count('void func_150E6ED8(u8 *arg0)')==1
    old=(B/'conker/retail_word_patches.us.csv').read_bytes();rows=list(csv.DictReader(old.decode().splitlines()));assert not any(r['function']==FN for r in rows)
    assert sum(r['filename']==OWNER for r in rows)==170
    stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n');guards=[]
    for i,(x,y)in diffs.items():
        r=dict(filename=OWNER,function=FN,offset=hex(i*4),expected=hex(x),replacement=hex(y),expected_relocations='-',replacement_relocations='-',note='Preserve retail EQ.S operand order; identical ordered equality and symmetric signaling-NaN invalid predicate, with every other word and binding direct from C',insert_after='',insert_after_relocations='',omit='false')
        writer.writerow(r);guards.append(r)
    ledger=O/'proposed-guards-v17.csv';assert not ledger.exists();ledger.write_bytes(old+stream.getvalue().encode())
    def emit(obj,guard,override=None,generic=False):
        if generic:return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',filename=OWNER,word_patches_path=guard,function_objects=override or{},rodata_symbol='D_800A1350')
        return pg.emit_padded_assembly(obj,B/'conker/asm/113D60.s',filename=OWNER,word_patches_path=guard,function_objects=override or{},rodata_symbol='D_800A1350')
    outputs={}
    for label,generic in(('generated',False),('generic',True)):
        selected=assemble(emit(RAW,ledger,generic=generic),'selected-v17-'+label)
        reference=assemble(emit(BASE,B/'conker/retail_word_patches.us.csv',{FN:original},generic=generic),'reference-v17-'+label)
        assert selected.read_bytes()==reference.read_bytes(),label
        assert same_functions(selected,B/('conker/build/'+SOURCE+'.o'),(FN,))==28
        assert normalized_pools(selected)==normalized_pools(B/('conker/build/'+SOURCE+'.o'))
        assert tuple(bound_blob(*payload(selected,FN),SYMBOLS))==tuple(bound_blob(truth,bindings,SYMBOLS))
        outputs[label]=dict(selected_SHA256=sha(selected),reference_SHA256=sha(reference),whole_owner_byte_identical_to_independent_reference=True)
    rejects=0
    for row in guards:
        for field in('expected','expected_relocations'):
            changed=[dict(r)for r in guards];bad=next(r for r in changed if r['offset']==row['offset']);bad[field]='0x0'if field=='expected'else'R_MIPS_32:wrong_symbol'
            s=io.StringIO(newline='');w=csv.DictWriter(s,fieldnames=list(rows[0]),lineterminator='\n');w.writerows(changed);p=O/('bad-guard-v17-'+row['offset']+'-'+field+'.csv');assert not p.exists();p.write_bytes(old+s.getvalue().encode())
            for generic in(False,True):
                try:emit(RAW,p,generic=generic)
                except ValueError:rejects+=1
                else:raise AssertionError('Changed guard accepted')
    result=dict(passed=True,raw_words=181,retail_words=181,frame=168,direct_words=179,guards=2,only_EQ_S_operand_swaps=True,all_other_words_and_relocations_identical=True,all_bit_pattern_ordered_equality_and_invalid_predicate_symmetry=True,FP_class_representative_pairs=len(classes)**2,owner_functions=29,other_raw_function_bodies_and_bindings_fixed=28,all_pools_fixed=True,prior_owner_guards_retained=170,effective_guard_rejects=rejects,original_SHA256=sha(original),raw_SHA256=sha(RAW),selected_source_SHA256=sha(SELECTED),guards_SHA256=sha(ledger),outputs=outputs,helper_parameter_refinement_f32_point_not_counted_as_recovery=True,source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
