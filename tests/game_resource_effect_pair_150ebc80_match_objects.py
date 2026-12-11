"""Prove the closed floating-register cycle and both complete-owner padders."""
from tools.experiments.game_resource_effect_pair_150ebc80_match import *
import io
from tools import pad_generated_object as pg,pad_c_object as pc
from tools.experiments.alternative_source_draft_word_screen import emit_function
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.game_owner_pool import normalized_pools
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
from tools.check_rate_driven_emitter_150e9e34_pool import _sections
SELECTED=O/'candidate-v5.c';RAW=O/'candidate-v5-owner.o';BASE=O/'baseline-v2-owner.o';ENTRY=0x150ebc80
def assemble(text,label):
    s=O/(label+'.s');obj=s.with_suffix('.o');assert not s.exists()and not obj.exists();s.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',relative(obj),relative(s)],cwd=C,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr;return obj
def rename(word):
    mapping={22:26,24:22,26:24};op,rs=word>>26,word>>21&31
    def field(w,at):
        n=w>>at&31;return(w&~(31<<at))|(mapping.get(n,n)<<at)
    if op==49:return field(word,16)
    if op==17 and rs in(0,4):return field(word,11)
    if op==17 and rs==16:
        for at in(6,11,16):word=field(word,at)
    return word
def emit(obj,route,guards,override=None):
    kw=dict(filename=OWNER,word_patches_path=guards,function_objects=override or{})
    return pg.emit_padded_assembly(obj,B/'conker/asm/1188E0.s',**kw)if route=='generated'else pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',**kw)
def reject(call):
    try:call()
    except(ValueError,AssertionError):return
    raise AssertionError('Changed input accepted')
def main():
    dest=O/'objects-v8.json';assert not dest.exists();j=json.loads((O/'candidate-v5.json').read_bytes());assert(j['words'],j['frame'],j['direct_words'])==(142,152,136)
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v8')
    data,refs=payload(RAW,FN);truth,bindings=payload(original,FN);a,b=struct.unpack('>142I',data),struct.unpack('>142I',truth);assert len(data)==len(truth)==568 and struct.pack('>142I',*bound_blob(truth,bindings,SYMBOLS))==(O/'original-target.bin').read_bytes()
    differences={i:(x,y)for i,(x,y)in enumerate(zip(a,b))if x!=y or refs.get(i*4,[])!=bindings.get(i*4,[])};assert set(differences)=={76,78,80,97,101,104}
    assert refs==bindings
    assert all((rename(x)if 76<=i<128 else x)==y for i,(x,y)in enumerate(zip(a,b)))
    assert a[:76]==b[:76]and a[128:]==b[128:]
    assert a[76]>>26==49 and all(a[i]>>26==17 and a[i]>>21&31==4 for i in(78,80))
    # Incoming high-FPR pairs are saved before definitions and identically restored.
    # The three defined constant roles are then permuted across ABI-preserving calls;
    # all uses, ordered FP expressions, memory operations and branches correspond.
    assert same_functions(BASE,RAW,(FN,))==4 and normalized_pools(BASE)==normalized_pools(RAW)
    old=(B/'conker/retail_word_patches.us.csv').read_bytes();rows=list(csv.DictReader(old.decode().splitlines()));assert not any(r['function']==FN for r in rows)
    text=io.StringIO(newline='');writer=csv.DictWriter(text,fieldnames=list(rows[0]),lineterminator='\n');rel=lambda r:';'.join(k+':'+n for k,n in r)or'-'
    for i,(x,y)in differences.items():writer.writerow(dict(filename=OWNER,function=FN,offset=hex(i*4),expected=hex(x),replacement=hex(y),expected_relocations=rel(refs.get(i*4,[])),replacement_relocations=rel(bindings.get(i*4,[])),note='Normalize the closed F22/F24/F26 constant-role cycle; preserve all calls, FP expression order, memory accesses, saved-register lifetimes and the 152-byte frame',insert_after='',insert_after_relocations='',omit='false'))
    ledger=O/'proposed-guards-v8.csv';assert not ledger.exists();ledger.write_bytes(old+text.getvalue().encode());routes={};word_rejects=0
    rawtext,fs,rr=parse_object(RAW);ss,chunk=_sections(RAW.read_bytes());text_section=next(s for i,n,s in ss if n=='.text')
    for route in('generated','generic'):
        prior=assemble(emit(BASE,route,B/'conker/retail_word_patches.us.csv'),'baseline-v8-'+route);assert prior.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
        reference=assemble(emit(BASE,route,B/'conker/retail_word_patches.us.csv',{FN:original}),'reference-v8-'+route);selected=assemble(emit(RAW,route,ledger),'selected-v8-'+route)
        assert selected.read_bytes()==reference.read_bytes()and payload(selected,FN)==payload(original,FN)
        assert same_functions(prior,selected,(FN,))==4 and normalized_pools(prior)==normalized_pools(selected)
        padded_text,padded_fns,_=parse_object(selected);start=padded_fns[FN]['value'];assert struct.pack('>142I',*bound_blob(*payload(selected,FN),SYMBOLS))+padded_text[start+568:start+576]==(O/'original-slot.bin').read_bytes()
        routes[route]=dict(object=selected.name,SHA256=sha(selected))
        for i,(x,y)in differences.items():
            changed=bytearray(RAW.read_bytes());at=text_section[4]+fs[FN]['value']+i*4;assert struct.unpack_from('>I',changed,at)[0]==x;struct.pack_into('>I',changed,at,x^1)
            bad=O/('bad-word-v8-'+route+'-%d.o'%i);assert not bad.exists();bad.write_bytes(changed);reject(lambda:emit(bad,route,ledger));word_rejects+=1
    text_index=next(i for i,n,s in ss if n=='.text');section=next(s for i,n,s in ss if s[1]==9 and s[7]==text_index);at=fs[FN]['value']+76*4
    records=[p for p in range(section[4],section[4]+section[5],8)if struct.unpack_from('>I',RAW.read_bytes(),p)[0]==at];assert len(records)==1
    changed=bytearray(RAW.read_bytes());info=struct.unpack_from('>I',changed,records[0]+4)[0];assert info&255==6;struct.pack_into('>I',changed,records[0]+4,(info&~255)|5)
    bad=O/'bad-relocation-v8.o';assert not bad.exists();bad.write_bytes(changed)
    for route in('generated','generic'):reject(lambda:emit(bad,route,ledger))
    links=0
    helpers=['func_150ADA20','func_150ADA68','func_150E83AC','func_151D8868','func_15164F0C','func_151D3FF4','func_151D5514','func_151541B8']
    for n,entry in enumerate((0x15008000,0x1f00fff0,0x10018010,0x15007ff0)):
        anchors={fn:0x15140000+0x1000*i+n*0x10000 for i,fn in enumerate(helpers)};anchors['D_800A14FC']=(0x80007ff0,0x80018010,0x8002fff4,0x80038000)[n];outputs={}
        for label,obj in(('original',original),('raw',RAW),('generated',O/routes['generated']['object']),('generic',O/routes['generic']['object'])):
            txt,fns,rels=parse_object(obj);asm,unresolved=emit_function(txt,fns[FN],rels,FN,anchors);assert not unresolved;ob=assemble(asm,'rebase-v8-%d-%s'%(n,label));ld=ob.with_suffix('.ld');elf=ob.with_suffix('.elf')
            ld.write_text('SECTIONS{. = 0x%X; .text : { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) }}\n'%entry+'\n'.join('%s = 0x%X;'%(k,v)for k,v in anchors.items()))
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-o',str(elf),str(ob)],capture_output=True,text=True);assert q.returncode==0,q.stderr
            outputs[label]=sections(elf)['.text'][1][:568];assert outputs[label]==struct.pack('>142I',*bound_blob(*payload(obj,FN),anchors));links+=1
        assert outputs['original']==outputs['generated']==outputs['generic']
    result=dict(passed=True,function=FN,body_words=142,slot_words=144,alignment_bytes=8,raw_frame=152,retail_frame=152,direct_words=136,guard_rows=6,closed_F22_F24_F26_role_cycle=True,all_saves_restores_local_homes_calls_access_order_and_FP_expression_trees_fixed=True,no_inserts_omits_frame_or_algorithm_guards=True,raw_neighbors_fixed=4,padded_neighbors_fixed=4,pools_fixed=True,prior_ledger_bytes_preserved=True,prior_owner_guards=sum(r['filename']==OWNER for r in rows),whole_owner_routes=routes,GNU_links=links,effective_word_guard_rejects=word_rejects,effective_relocation_rejects=2,raw_transient_FPR_identity_differs_not_claimed=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
