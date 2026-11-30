from tools.experiments import game_vm_oscillator_150ae2a0_packet as target_packet
"""Independently assemble restored code and qualify both complete-owner padders."""
import json,re,struct,subprocess,sys
from tools.experiments import game_vm_oscillator_150ae2a0_compile as m
from tools import pad_generated_object as generated
sys.modules['pad_generated_object']=generated
from tools import pad_c_object as generic
O=m.O;B=m.B;R=m.R;C=m.C;FN=m.FN;OWNER='generated_DAFA0'

def assemble(text,path):
    p=path.with_suffix('.s');p.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(path),str(p)],cwd=R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr

def bound(obj,fn):
    data,refs=m.payload(obj,fn);special={'sinf':0x15047d60,'cosf':0x15047c00}
    syms={n:special[n]if n in special else int(n.removesuffix('_game').rsplit('_',1)[1],16)for rows in refs.values()for _,n in rows}
    return struct.pack('>'+str(len(data)//4)+'I',*m.bound_blob(data,refs,syms))

def neighbors(before,after):
    _,a,_=m.parse_object(before);_,b,_=m.parse_object(after)
    declared={'func_150ADAF0','func_150AE280',FN};left=set(a)-declared;right=set(b)-declared
    assert left==right=={'func_150AE35C','func_150AE36C'},(left,right)
    assert set(a)<=declared|left and set(b)==declared|right
    for name in left:assert m.payload(before,name)==m.payload(after,name),name
    return len(left)

def main():
    target_packet.prepare()
    before=O/'before-owner.o';raw=O/'qualified-owner.o';old=B/'conker/retail_layout.us.txt';new=O/'proposed-layout.txt';guards=B/'conker/retail_word_patches.us.csv'
    assert neighbors(before,raw)==2
    assert m.normalized_pools(before)==m.normalized_pools(raw)=={'.rodata':None,'.data':None}
    original=(O/'original-owner.s').read_text();vm=original[:original.index('    /* DB748')]
    vm=vm.replace('endlabel func_150ADAF0','.size func_150ADAF0,.-func_150ADAF0').rstrip()+'\n.size func_150AE280,.-func_150AE280\n'
    independent=O/'replay-independent-handwritten.o';assemble(vm,independent)
    assert bound(independent,'func_150ADAF0')==(O/'original-owner.bin').read_bytes()[:1936]
    assert bound(independent,'func_150AE280')==(O/'original-exit-slot.bin').read_bytes()[:24]
    target=O/'replay-independent-original-target.o';s=(O/'original-function.s').read_text();s=s.replace('endlabel '+FN,'.size '+FN+',.-'+FN);assemble(s,target)
    assert bound(target,FN)==(O/'original-function.bin').read_bytes()
    for name,n in [('func_150ADAF0',484),('func_150AE280',6),(FN,47)]:
        ref=target if name==FN else independent
        assert m.payload(raw,name)==m.payload(ref,name),(name,'raw original identity')
    objects={}
    for phase,obj,layout,asm in [('before',before,old,O/'original-owner.s'),('proposed',raw,new,O/'proposed-original-owner.s')]:
        for kind in('generic','generated'):
            text=generic.emit_padded_assembly(obj,layout,OWNER,word_patches_path=guards)if kind=='generic'else generated.emit_padded_assembly(obj,asm,filename=OWNER,word_patches_path=guards)
            out=O/('replay-'+phase+'-'+kind+'.o');assemble(text,out);objects[phase,kind]=out
            if phase=='before'and kind=='generated':assert out.read_bytes()==(B/'conker/build/src/game/generated_DAFA0.c.o').read_bytes()
            if phase=='proposed':
                for name in('func_150ADAF0','func_150AE280',FN):assert m.payload(out,name)==m.payload(target if name==FN else independent,name)
                assert neighbors(objects['before',kind],out)==2
        # The generated padder retains named original jump labels. The generic
        # padder has no such input; require exact text/functions/relocations and
        # account for that pre-existing symbol-only distinction separately.
        a,af,ar=m.parse_object(objects[phase,'generic']);b,bf,br=m.parse_object(objects[phase,'generated']);assert(a,ar)==(b,br)
        assert {n:(f['value'],f['size'])for n,f in af.items()}=={n:(f['value'],f['size'])for n,f in bf.items()}
    # Independent reference substitutes all three original bodies into the
    # qualified primary; the two unchanged C neighbors are byte-checked above.
    for kind in('generic','generated'):
        refs={'func_150ADAF0':independent,'func_150AE280':independent,FN:target}
        text=generic.emit_padded_assembly(raw,new,OWNER,function_objects=refs,word_patches_path=guards)if kind=='generic'else generated.emit_padded_assembly(raw,O/'proposed-original-owner.s',filename=OWNER,function_objects=refs,word_patches_path=guards)
        out=O/('replay-independent-original-'+kind+'-owner.o');assemble(text,out);assert out.read_bytes()==objects['proposed',kind].read_bytes()
    q=dict(raw_C_words=47,retail_words=47,frame=40,guards=0,insertions=0,omissions=0,direct_C_equal_independent_ASM_and_ROM=True,restored_interpreter_words=484,restored_unwind_words=6,unwind_alignment_words=2,owner_slot_words=688,owner_function_slots_before=4,owner_function_slots_after=5,unchanged_C_neighbors=2,both_padders_text_function_extents_and_relocations_equal=True,generated_label_metadata_difference_preexists=True,independent_original_complete_owners_equal=True,original_instruction_annotations_unchanged=True,actual_Make_pending=True,padded_SHA256=m.sha(objects['proposed','generated']),source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-owner.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
