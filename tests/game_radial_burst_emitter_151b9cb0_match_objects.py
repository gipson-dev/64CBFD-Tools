"""Both complete owner padders, explicitly declared ABI neighbor, and real links."""
from tools.experiments.game_radial_burst_emitter_151b9cb0_match import *
from tools import pad_generated_object as pg,pad_c_object as pc
from tools.experiments.alternative_source_draft_word_screen import emit_function
from tools.experiments.game_actor_classifier_candidates import sections
SELECTED=O/'candidate-v10.c';RAW=O/'candidate-v10-owner.o';BASE=O/'baseline-v2-owner.o';ENTRY=0x151B9CB0;NEIGHBOR='func_151B9690'
def assemble(text,label):
    p=O/(label+'.s');obj=p.with_suffix('.o');assert not p.exists()and not obj.exists();p.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',relative(obj),relative(p)],cwd=C,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr;return obj
def emit(obj,override=None,generic=False):
    if generic:return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',filename=OWNER,word_patches_path=B/'conker/retail_word_patches.us.csv',function_objects=override or{})
    return pg.emit_padded_assembly(obj,B/'conker/asm/1E6B40.s',filename=OWNER,word_patches_path=B/'conker/retail_word_patches.us.csv',function_objects=override or{})
def main():
    dest=O/'objects-v23.json';assert not dest.exists()
    for n in('qualified-v15','guest-v16','interfaces-v17','native-v20'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v23')
    assert payload(RAW,FN)==payload(original,FN)
    assert tuple(bound_blob(*payload(original,FN),SYMBOLS))==struct.unpack('>147I',(O/'original-target.bin').read_bytes())
    old,refs=payload(BASE,NEIGHBOR);assert old==struct.pack('>3I',0x1025,0x03e00008,0)and not refs
    stores=tuple((43<<26)|(29<<21)|((4+i)<<16)|(i*4)for i in range(4));expected=struct.pack('>4I',*stores)+old
    text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\nglabel '+NEIGHBOR+'\n'+''.join('    .word 0x%08X\n'%w for w in struct.unpack('>7I',expected))+'endlabel '+NEIGHBOR+'\n.size '+NEIGHBOR+',.-'+NEIGHBOR+'\n'
    neighbor=assemble(text,'typed-neighbor-reference-v23');assert payload(RAW,NEIGHBOR)==payload(neighbor,NEIGHBOR)==(expected,{})
    gold=B/('conker/build/'+SOURCE+'.o');outputs={}
    assert same_functions(BASE,RAW,(FN,NEIGHBOR))==2 and normalized_pools(BASE)==normalized_pools(RAW)
    for label,generic in(('generated',False),('generic',True)):
        baseline=assemble(emit(BASE,generic=generic),'baseline-v23-'+label)
        selected=assemble(emit(RAW,generic=generic),'selected-v23-'+label)
        reference=assemble(emit(BASE,{FN:original,NEIGHBOR:neighbor},generic=generic),'reference-v23-'+label)
        assert baseline.read_bytes()==gold.read_bytes()
        assert selected.read_bytes()==reference.read_bytes()and payload(selected,FN)==payload(original,FN)and payload(selected,NEIGHBOR)==(expected,{})
        assert same_functions(selected,gold,(FN,NEIGHBOR))==2 and normalized_pools(selected)==normalized_pools(gold)
        # The single alignment word is outside the function's 588-byte body.
        txt,fns,_=parse_object(selected);start=fns[FN]['value'];assert txt[start+588:start+592]==bytes(4);assert struct.pack('>147I',*bound_blob(*payload(selected,FN),SYMBOLS))+bytes(4)==(O/'original-slot.bin').read_bytes()
        outputs[label]=dict(SHA256=sha(selected),whole_owner_equals_independent_two_function_substitution=True)
    assert (O/'selected-v23-generated.o').read_bytes()==(O/'selected-v23-generic.o').read_bytes()
    links=0
    for n,entry in enumerate((0x15008000,0x1f00fff0,0x10018010,0x15007ff0)):
        anchors=dict(D_800BE9E4=(0x80007ff0,0x80018010,0x8002fff4,0x80038000)[n],func_151B9690=0x10014000+n*0x10000,func_1516972C=0x10018000+n*0x10000);bound={}
        for label,obj in(('original',original),('raw',RAW),('generated',O/'selected-v23-generated.o'),('generic',O/'selected-v23-generic.o')):
            txt,fns,rr=parse_object(obj);asm,missing=emit_function(txt,fns[FN],rr,FN,anchors);assert not missing
            ob=assemble(asm,'rebase-v23-%d-%s'%(n,label));ld=ob.with_suffix('.ld');elf=ob.with_suffix('.elf')
            ld.write_text('SECTIONS{. = 0x%X; .text : { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) }}\n'%entry+'\n'.join('%s = 0x%X;'%(k,v)for k,v in anchors.items()))
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-o',str(elf),str(ob)],capture_output=True,text=True);assert q.returncode==0,q.stderr
            bound[label]=sections(elf)['.text'][1][:588];assert bound[label]==struct.pack('>147I',*bound_blob(*payload(obj,FN),anchors));links+=1
        assert len(set(bound.values()))==1
    row=dict(passed=True,body_words=147,alignment_words=1,frame=120,direct_words=147,guards_added=0,existing_guard_manifest_unchanged=True,whole_owner_functions=4,other_two_raw_and_padded_functions_and_pools_fixed=True,typed_neighbor_all7_words_explicitly_audited_and_reference_linked=True,neighbor_stays_unmatched_and_uncredited=True,both_padders_equal_complete_independent_declared_substitution=True,GNU_rebased_links=links,three_named_bindings_and_signed_HI_LO_carries_checked=True,outputs=outputs,source_SHA256=sha(SELECTED),raw_SHA256=sha(RAW),source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
