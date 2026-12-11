"""Full ordinary-owner proof plus isolated generated-root guard qualification."""
from tools.experiments.game_callback_effect_pair_15070d24_match import *
import io
from tools import pad_generated_object as pg,pad_c_object as pc
from tools.experiments.alternative_source_draft_word_screen import emit_function
from tools.experiments.game_actor_classifier_candidates import sections
from tools.check_rate_driven_emitter_150e9e34_pool import _sections
def prove_homes(a,b):
    assert len(a)==len(b)==143
    differences={i for i,(x,y)in enumerate(zip(a,b))if x!=y};assert differences=={56,58,59,61}
    assert a[0]==b[0]==0x27bdff70 and a[1]==b[1]==0xafbf003c and a[2]==b[2]==0xafa40090
    normalized=list(a)
    for i,old,new,op,reg in((56,0x50,0x44,43,2),(58,0x54,0x48,43,2),(59,0x50,0x44,35,12),(61,0x54,0x48,35,10)):
        w=a[i];assert(w>>26,w>>21&31,w>>16&31,w&65535)==(op,29,reg,old)
        normalized[i]=(w&0xffff0000)|new
    assert tuple(normalized)==tuple(b)
    accesses=lambda ws,at:[i for i,w in enumerate(ws)if 32<=w>>26<=63 and(w>>21&31)==29 and(w&65535)==at]
    assert accesses(a,0x50)==[56,59,115]and accesses(a,0x54)==[58,61,117]and accesses(a,0x58)==[119]
    assert not accesses(a,0x44)and not accesses(a,0x48)
    assert accesses(b,0x44)==[56,59]and accesses(b,0x48)==[58,61]
    assert [i for i,w in enumerate(a)if w>>26==9 and(w>>21&31)==29 and(w&65535)in(0x50,0x54)]==[133]
    assert a[133]==0x27a50050 and all(a[i]>>26==43 for i in(115,117,119))
    assert [i for i,w in enumerate(a)if w>>26 in(1,4,5,6,7,20,21,22,23)]==[24,29]
    # RNG array contents die after loads59/61. The Header2 member is written
    # at115/117/119 and its address is first published at133. No pointer into
    # either private RNG home is published during the RNG lifetime.
    return True
SELECTED=O/'candidate-v16.c';RAW=O/'candidate-v16-owner.o';BASE=O/'baseline-v2-owner.o';ENTRY=0x15070d24

def assemble(text,label):
    s=O/(label+'.s');obj=s.with_suffix('.o');assert not s.exists()and not obj.exists();s.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',relative(obj),relative(s)],cwd=C,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-3500:];return obj

def emit_owner(obj,guards,override=None):return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',filename=OWNER,word_patches_path=guards,function_objects=override or{})
def emit_root(obj,guards):return pg.emit_padded_assembly(obj,O/'original.s',filename=OWNER,word_patches_path=guards)
def reject(call):
    try:call()
    except(ValueError,AssertionError):return
    raise AssertionError('Changed input accepted')

def main():
    dest=O/'objects-v15.json';assert not dest.exists();fit=json.loads((O/'candidate-v16.json').read_bytes());assert(fit['words'],fit['frame'],fit['direct_words'])==(143,144,139)
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v15')
    data,refs=payload(RAW,FN);truth,bindings=payload(original,FN);a,b=struct.unpack('>143I',data),struct.unpack('>143I',truth)
    assert refs==bindings and struct.pack('>143I',*bound_blob(truth,bindings,SYMBOLS))==(O/'original-target.bin').read_bytes();assert prove_homes(a,b)
    assert same_functions(BASE,RAW,(FN,))==327 and normalized_pools(BASE)==normalized_pools(RAW)
    try:pg.emit_padded_assembly(BASE,O/'retail-span-adapter-v14.s',filename=OWNER,word_patches_path=B/'conker/retail_word_patches.us.csv')
    except ValueError as exc:
        unsupported=str(exc);assert unsupported=='patched func_1506EE60 is 0x50 bytes but its retail span is only 0x4C',unsupported
    else:raise AssertionError('Recheck secondary whole-owner applicability')
    old=(B/'conker/retail_word_patches.us.csv').read_bytes();rows=list(csv.DictReader(old.decode().splitlines()));assert not any(r['function']==FN for r in rows)
    stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n');difference={i:(x,y)for i,(x,y)in enumerate(zip(a,b))if x!=y};newrows=[]
    for i,(x,y)in difference.items():
        assert not refs.get(i*4)and not bindings.get(i*4)
        row=dict(filename=OWNER,function=FN,offset=hex(i*4),expected=hex(x),replacement=hex(y),expected_relocations='-',replacement_relocations='-',note='Normalize two private RNG homes only during their first-submission lifetime; retain the 144-byte frame, call order, published pointers and later Header2 coordinate writes',insert_after='',insert_after_relocations='',omit='false');writer.writerow(row);newrows.append(row)
    ledger=O/'proposed-guards-v15.csv';assert not ledger.exists();ledger.write_bytes(old+stream.getvalue().encode())
    rootledger=O/'root-guards-v15.csv';assert not rootledger.exists();stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n');writer.writeheader();writer.writerows(newrows);rootledger.write_text(stream.getvalue())
    prior=assemble(emit_owner(BASE,B/'conker/retail_word_patches.us.csv'),'baseline-v15-generic');assert prior.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
    reference=assemble(emit_owner(BASE,B/'conker/retail_word_patches.us.csv',{FN:original}),'reference-v15-generic');selected=assemble(emit_owner(RAW,ledger),'selected-v15-generic')
    assert selected.read_bytes()==reference.read_bytes()and payload(selected,FN)==payload(original,FN)and same_functions(prior,selected,(FN,))==327 and normalized_pools(prior)==normalized_pools(selected)
    txt,fs,rs=parse_object(RAW);asm,missing=emit_function(txt,fs[FN],rs,FN,SYMBOLS);assert not missing;isolated=assemble(asm,'isolated-raw-v15');assert payload(isolated,FN)==payload(RAW,FN)
    generated=assemble(emit_root(isolated,rootledger),'selected-v15-generated-root');assert payload(generated,FN)==payload(original,FN)
    word_rejects=relocation_rejects=0
    for label,obj,emit,guards in(('generic',RAW,emit_owner,ledger),('generated-root',isolated,emit_root,rootledger)):
        ss,_=_sections(obj.read_bytes());section=next(s for _,n,s in ss if n=='.text');_,fns,_=parse_object(obj)
        for i,(x,y)in difference.items():
            changed=bytearray(obj.read_bytes());at=section[4]+fns[FN]['value']+4*i;assert struct.unpack_from('>I',changed,at)[0]==x;struct.pack_into('>I',changed,at,x^1);p=O/('bad-word-v15-'+label+'-%d.o'%i);assert not p.exists();p.write_bytes(changed);reject(lambda:emit(p,guards));word_rejects+=1
        text_index=next(i for i,n,s in ss if n=='.text');relsec=next(s for _,n,s in ss if s[1]==9 and s[7]==text_index);oldat=fns[FN]['value']+55*4;newat=fns[FN]['value']+56*4
        matches=[at for at in range(relsec[4],relsec[4]+relsec[5],8)if struct.unpack_from('>I',obj.read_bytes(),at)[0]==oldat];assert len(matches)==1
        changed=bytearray(obj.read_bytes());assert struct.unpack_from('>I',changed,matches[0]+4)[0]&255==4;struct.pack_into('>I',changed,matches[0],newat);p=O/('bad-relocation-v15-'+label+'.o');assert not p.exists();p.write_bytes(changed);reject(lambda:emit(p,guards));relocation_rejects+=1
    helpers=('func_150ADA20','func_150ADA68','func_15143134','func_15102B38','func_151602C0');globals_=('D_80099B88','D_80099B94','D_800D154C','D_80099F2C');links=0
    for n,entry in enumerate((0x15008000,0x1f00fff0,0x10018010,0x15007ff0)):
        anchors={fn:0x15140000+0x1000*i+n*0x10000 for i,fn in enumerate(helpers)};anchors.update({name:(0x80007ff0,0x80018010,0x8002fff4,0x80038000)[(n+i)%4]+i*0x40000 for i,name in enumerate(globals_)});outputs={}
        for label,obj in(('original',original),('raw',RAW),('generic',selected),('generated-root',generated)):
            text,fns,rels=parse_object(obj);asm,unresolved=emit_function(text,fns[FN],rels,FN,anchors);assert not unresolved;ob=assemble(asm,'rebase-v15-%d-%s'%(n,label));ld=ob.with_suffix('.ld');elf=ob.with_suffix('.elf')
            ld.write_text('SECTIONS{. = 0x%X; .text : { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) }}\n'%entry+'\n'.join('%s = 0x%X;'%(k,v)for k,v in anchors.items()))
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-o',str(elf),str(ob)],capture_output=True,text=True);assert q.returncode==0,q.stderr
            outputs[label]=sections(elf)['.text'][1][:572];assert outputs[label]==struct.pack('>143I',*bound_blob(*payload(obj,FN),anchors));links+=1
        assert outputs['original']==outputs['generic']==outputs['generated-root']
    result=dict(passed=True,function=FN,body_words=143,frame=144,direct_words=139,guard_rows=4,two_private_RNG_lifetimes_end_before_Header2_writes_and_pointer_publication=True,source_explicitly_sequences_RNG_draws=True,no_insert_omit_frame_call_or_algorithm_guards=True,all327_other_raw_and_padded_functions_and_pools_fixed=True,complete_generic_owner_equals_independent_original_substitution=True,prior_owner_guards=487,prior_ledger_bytes_preserved=True,whole_owner_generic=dict(object=selected.name,SHA256=sha(selected)),isolated_generated_root=dict(object=generated.name,SHA256=sha(generated)),whole_generated_owner_not_supported_due_to_preexisting_overflow=unsupported,generated_full_owner_not_claimed=True,GNU_links=links,effective_word_rejects=word_rejects,effective_relocation_rejects=relocation_rejects,raw_unused_private_frame_bytes_differ_not_claimed_equal=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
