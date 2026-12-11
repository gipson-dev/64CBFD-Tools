"""Qualify the complete generic owner and isolated generated-root guard route."""
from tools.experiments.game_actor_effect_selector_15070f60_match import *
from tools.tests.game_actor_effect_selector_15070f60_match_symbolic import proof
from tools import pad_generated_object as pg,pad_c_object as pc
from tools.experiments.alternative_source_draft_word_screen import emit_function
from tools.experiments.game_actor_classifier_candidates import sections
from tools.check_rate_driven_emitter_150e9e34_pool import _sections
import io
SELECTED=O/'candidate-v6.c';RAW=O/'candidate-v6-owner.o';BASE=O/'baseline-v2-owner.o';ENTRY=0x15070f60


def assemble(text,label):
    s=O/(label+'.s');obj=s.with_suffix('.o');assert not s.exists()and not obj.exists();s.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',relative(obj),relative(s)],cwd=C,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-2500:];return obj


def emit_owner(obj,guards,override=None):return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',filename=OWNER,word_patches_path=guards,function_objects=override or{})
def emit_root(obj,guards):return pg.emit_padded_assembly(obj,O/'original.s',filename=OWNER,word_patches_path=guards)


def reject(call):
    try:call()
    except(ValueError,AssertionError):return
    raise AssertionError('Changed input accepted')


def main():
    dest=O/'objects-v17.json';assert not dest.exists()and json.loads((O/'symbolic-v15.json').read_bytes())['passed']
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v17')
    data,refs=payload(RAW,FN);truth,bindings=payload(original,FN);a,b=struct.unpack('>180I',data),struct.unpack('>180I',truth)
    bound_a=tuple(bound_blob(data,refs,SYMBOLS));bound_b=tuple(bound_blob(truth,bindings,SYMBOLS));assert struct.pack('>180I',*bound_b)==(O/'original-target.bin').read_bytes();assert proof(bound_b,bound_a)==12
    differences={i:(x,y)for i,(x,y)in enumerate(zip(a,b))if x!=y or refs.get(i*4,[])!=bindings.get(i*4,[])};assert len(differences)==53
    assert same_functions(BASE,RAW,(FN,))==327 and normalized_pools(BASE)==normalized_pools(RAW)
    for i in differences:
        if a[i]>>26==17 or b[i]>>26==17:
            assert a[i]>>21==b[i]>>21==544 and(a[i]&~(31<<16))==(b[i]&~(31<<16)),('Only MFC1 GPR destination renames are allowed',i)
        else:assert a[i]>>26 not in(1,2,3,4,5,6,7,20,21,22,23,49,57)and b[i]>>26 not in(1,2,3,4,5,6,7,20,21,22,23,49,57)
    # The span adapter establishes only secondary whole-owner applicability;
    # it is not represented as a complete independent original ASM corpus.
    layout=pc.load_layout(B/'conker/retail_layout.us.txt',OWNER);assert len(layout)==328;rom=(R/'conker/conker.us.bin').read_bytes();index=[]
    for row in layout:
        index.append('glabel '+row['name'])
        for va in sorted({row['address'],row['end']-4}):
            off=va-0x15000000+0x2d4b0;w=struct.unpack_from('>I',rom,off)[0];index.append('/* %X %08X %08X */ .word 0x%08X'%(off,va,w,w))
    adapter=O/'retail-span-adapter-v17.s';assert not adapter.exists();adapter.write_text('\n'.join(index)+'\n')
    try:pg.emit_padded_assembly(BASE,adapter,filename=OWNER,word_patches_path=B/'conker/retail_word_patches.us.csv')
    except ValueError as e:unsupported=str(e);assert unsupported=='patched func_1506EE60 is 0x50 bytes but its retail span is only 0x4C',unsupported
    else:raise AssertionError('Recheck whole generated-owner applicability')
    old=(B/'conker/retail_word_patches.us.csv').read_bytes();rows=list(csv.DictReader(old.decode().splitlines()));assert not any(r['function']==FN for r in rows)
    signature=lambda values:';'.join(kind+':'+symbol for kind,symbol in values)or'-';stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n');newrows=[]
    for i,(x,y)in differences.items():
        row=dict(filename=OWNER,function=FN,offset=hex(i*4),expected=hex(x),replacement=hex(y),expected_relocations=signature(refs.get(i*4,[])),replacement_relocations=signature(bindings.get(i*4,[])),note='Normalize the closed register allocation and private outgoing-home schedule; preserve all 12 calls, branch predicates, live SDK object homes, ordered FP operations and the 152-byte frame',insert_after='',insert_after_relocations='',omit='false');writer.writerow(row);newrows.append(row)
    ledger=O/'proposed-guards-v17.csv';assert not ledger.exists();ledger.write_bytes(old+stream.getvalue().encode())
    rootledger=O/'root-guards-v17.csv';assert not rootledger.exists();stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n');writer.writeheader();writer.writerows(newrows);rootledger.write_text(stream.getvalue())
    prior=assemble(emit_owner(BASE,B/'conker/retail_word_patches.us.csv'),'baseline-v17-generic');assert prior.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
    reference=assemble(emit_owner(BASE,B/'conker/retail_word_patches.us.csv',{FN:original}),'reference-v17-generic');selected=assemble(emit_owner(RAW,ledger),'selected-v17-generic')
    assert selected.read_bytes()==reference.read_bytes()and payload(selected,FN)==payload(original,FN)and same_functions(prior,selected,(FN,))==327 and normalized_pools(prior)==normalized_pools(selected)
    text,fns,relocs=parse_object(RAW);asm,missing=emit_function(text,fns[FN],relocs,FN,SYMBOLS);assert not missing;isolated=assemble(asm,'isolated-raw-v17');assert payload(isolated,FN)==payload(RAW,FN)
    generated=assemble(emit_root(isolated,rootledger),'selected-v17-generated-root');assert payload(generated,FN)==payload(original,FN)
    word_rejects=relocation_rejects=0
    for label,obj,emit,guards in(('generic',RAW,emit_owner,ledger),('generated-root',isolated,emit_root,rootledger)):
        ss,_=_sections(obj.read_bytes());section=next(s for _,n,s in ss if n=='.text');_,functions,_=parse_object(obj)
        for i,(x,y)in differences.items():
            changed=bytearray(obj.read_bytes());at=section[4]+functions[FN]['value']+4*i;assert struct.unpack_from('>I',changed,at)[0]==x;struct.pack_into('>I',changed,at,x^1);p=O/('bad-word-v17-'+label+'-%d.o'%i);assert not p.exists();p.write_bytes(changed);reject(lambda:emit(p,guards));word_rejects+=1
        textindex=next(i for i,n,s in ss if n=='.text');relsec=next(s for _,n,s in ss if s[1]==9 and s[7]==textindex)
        for number,(word,kind)in enumerate(((89,6),(96,5),(105,4))):
            offset=functions[FN]['value']+word*4;positions=[at for at in range(relsec[4],relsec[4]+relsec[5],8)if struct.unpack_from('>I',obj.read_bytes(),at)[0]==offset];assert len(positions)==1
            changed=bytearray(obj.read_bytes());at=positions[0]
            if word==105:struct.pack_into('>I',changed,at,functions[FN]['value']+83*4)
            else:
                info=struct.unpack_from('>I',changed,at+4)[0];struct.pack_into('>I',changed,at+4,(info&~255)|kind)
            p=O/('bad-relocation-v17-'+label+'-%d.o'%number);assert not p.exists();p.write_bytes(changed);reject(lambda:emit(p,guards));relocation_rejects+=1
    helpers=('func_150ADA20','func_150ADA68','func_15143134','func_15102B38','func_151602C0','func_151D5404','func_151D5334');globals_=('D_80099BA0','D_80099BAC','D_800D154C');links=0
    for n,entry in enumerate((0x15008000,0x1f00fff0,0x10018010,0x15007ff0)):
        anchors={fn:0x15140000+0x1000*i+n*0x10000 for i,fn in enumerate(helpers)};anchors.update({name:(0x80007ff0,0x80018010,0x8002fff4,0x80038000)[(n+i)%4]+i*0x40000 for i,name in enumerate(globals_)});outputs={}
        for label,obj in(('original',original),('raw',RAW),('generic',selected),('generated-root',generated)):
            text,functions,relocs=parse_object(obj);asm,missing=emit_function(text,functions[FN],relocs,FN,anchors);assert not missing;ob=assemble(asm,'rebase-v17-%d-%s'%(n,label));ld=ob.with_suffix('.ld');elf=ob.with_suffix('.elf')
            ld.write_text('SECTIONS{. = 0x%X; .text : { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) }}\n'%entry+'\n'.join('%s = 0x%X;'%(k,v)for k,v in anchors.items()))
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-o',str(elf),str(ob)],capture_output=True,text=True);assert q.returncode==0,q.stderr;outputs[label]=sections(elf)['.text'][1][:720];assert outputs[label]==struct.pack('>180I',*bound_blob(*payload(obj,FN),anchors));links+=1
        assert outputs['original']==outputs['generic']==outputs['generated-root']
    result=dict(passed=True,function=FN,words=180,frame=152,direct_words=127,guard_rows=53,all327_other_raw_and_padded_functions_and_pools_fixed=True,complete_generic_owner_equals_independent_original_substitution=True,prior_owner_guards=491,prior_ledger_bytes_preserved=True,whole_owner_generic=dict(object=selected.name,SHA256=sha(selected)),isolated_generated_root=dict(object=generated.name,SHA256=sha(generated)),whole_generated_owner_not_supported_due_to_preexisting_overflow=unsupported,generated_full_owner_not_claimed=True,no_insert_omit_frame_branch_call_FP_computation_or_algorithm_guards=True,symbolic_register_and_private_schedule_proof_paths=12,complete_private_memory_and_call_boundaries_equal_without_exclusions=True,GNU_links=links,effective_word_rejects=word_rejects,effective_relocation_rejects=relocation_rejects,raw_fault_prefix_identity_and_hardware_FCSR_not_claimed=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)


if __name__=='__main__':main()
