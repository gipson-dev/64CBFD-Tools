"""Verify derived guard words and both whole-owner padding/linking routes."""
from tools.tests.game_region_motion_callback_150c79bc_match_roles import *
from tools.tests.game_region_motion_callback_150c79bc_match_symbolic import proof
from tools import pad_generated_object as pg,pad_c_object as pc
from tools.check_rate_driven_emitter_150e9e34_pool import _sections
from tools.experiments.alternative_source_draft_word_screen import emit_function
from tools.experiments.game_actor_classifier_candidates import sections
import io

def assemble(text,label):
    s=O/(label+'.s');obj=s.with_suffix('.o');assert not s.exists()and not obj.exists();s.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',relative(obj),relative(s)],cwd=C,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr;return obj

def emit(obj,guard,override=None,generic=False):
    if generic:return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',filename=OWNER,word_patches_path=guard,function_objects=override or{})
    return pg.emit_padded_assembly(obj,B/'conker/asm/F4D20.s',filename=OWNER,word_patches_path=guard,function_objects=override or{})

def rejected(f):
    try:f()
    except(ValueError,AssertionError):return
    raise AssertionError('Changed guarded input accepted')

def main():
    dest=O/'objects-v26.json';assert not dest.exists()and json.loads((O/'symbolic-v25.json').read_bytes())['passed']
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v26')
    data,refs=payload(RAW,FN);truth,bindings=payload(original,FN);a,b=struct.unpack('>181I',data),struct.unpack('>181I',truth)
    assert normalize(data,refs)==(truth,bindings)
    assert tuple(bound_blob(truth,bindings,SYMBOLS))==struct.unpack('>181I',(O/'original-target.bin').read_bytes())
    assert proof(tuple(bound_blob(truth,bindings,SYMBOLS)),tuple(bound_blob(data,refs,SYMBOLS)))==60
    assert same_functions(BASE,RAW,(FN,))==6 and normalized_pools(BASE)==normalized_pools(RAW)
    old=(B/'conker/retail_word_patches.us.csv').read_bytes();rows=list(csv.DictReader(old.decode().splitlines()));assert not any(r['function']==FN for r in rows)
    assert sum(r['filename']==OWNER for r in rows)==12
    sig=lambda vs:';'.join(k+':'+n for k,n in vs)or'-'
    differences={i:(x,y)for i,(x,y)in enumerate(zip(a,b))if x!=y or refs.get(i*4,[])!=bindings.get(i*4,[])}
    stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n');new=[]
    for i,(x,y)in differences.items():
        row=dict(filename=OWNER,function=FN,offset=hex(i*4),expected=hex(x),replacement=hex(y),expected_relocations=sig(refs.get(i*4,[])),replacement_relocations=sig(bindings.get(i*4,[])),note='Preserve closed callback scalar roles, unescaped private word home and independent gate-address/argument schedule; every instruction derives from the complete C body',insert_after='',insert_after_relocations='',omit='false');writer.writerow(row);new.append(row)
    ledger=O/'proposed-guards-v26.csv';assert not ledger.exists();ledger.write_bytes(old+stream.getvalue().encode())
    outputs={}
    for label,generic in(('generated',False),('generic',True)):
        prior=assemble(emit(BASE,B/'conker/retail_word_patches.us.csv',generic=generic),'baseline-v26-'+label)
        selected=assemble(emit(RAW,ledger,generic=generic),'selected-v26-'+label)
        reference=assemble(emit(BASE,B/'conker/retail_word_patches.us.csv',{FN:original},generic=generic),'reference-v26-'+label)
        gold=B/('conker/build/'+SOURCE+'.o');assert prior.read_bytes()==gold.read_bytes()
        assert selected.read_bytes()==reference.read_bytes()and payload(selected,FN)==(truth,bindings)
        assert same_functions(selected,gold,(FN,))==6 and normalized_pools(selected)==normalized_pools(gold)
        outputs[label]=dict(selected_SHA256=sha(selected),reference_SHA256=sha(reference),complete_owner_equals_independent_original_substitution=True)
    word_rejects=relocation_rejects=0
    ss,_=_sections(RAW.read_bytes());textsec=next(s for _,n,s in ss if n=='.text');_,functions,_=parse_object(RAW);offset=functions[FN]['value']
    for i,(x,y)in differences.items():
        changed=bytearray(RAW.read_bytes());at=textsec[4]+offset+4*i;assert struct.unpack_from('>I',changed,at)[0]==x;struct.pack_into('>I',changed,at,x^1);obj=O/('bad-word-v26-%d.o'%i);assert not obj.exists();obj.write_bytes(changed)
        for generic in(False,True):rejected(lambda:emit(obj,ledger,generic=generic));word_rejects+=1
    for i in(19,47,64):
        bad=[dict(r)for r in new];r=next(r for r in bad if int(r['offset'],16)==i*4);r['expected_relocations']='R_MIPS_32:wrong_symbol'
        s=io.StringIO(newline='');w=csv.DictWriter(s,fieldnames=list(rows[0]),lineterminator='\n');w.writerows(bad);p=O/('bad-relocation-v26-%d.csv'%i);assert not p.exists();p.write_bytes(old+s.getvalue().encode())
        for generic in(False,True):rejected(lambda:emit(RAW,p,generic=generic));relocation_rejects+=1
    names=('D_800DBFF0','D_800887F4','D_800A04D0','D_800A04D4','func_1000D96C','func_1000DE1C','func_150ADA20','func_150489B0','func_15048A40','func_15179FE0');links=0
    for n,entry in enumerate((0x15008000,0x1f00fff0,0x10018010,0x15007ff0)):
        anchors={name:(0x80007ff0,0x80018010,0x8002fff4,0x80038000)[(n+i)%4]+i*0x40000 if i<4 else 0x10010000+i*0x4000+n*0x10000 for i,name in enumerate(names)};bound={}
        for label,obj in(('original',original),('raw',RAW),('generated',O/'selected-v26-generated.o'),('generic',O/'selected-v26-generic.o')):
            text,fns,rr=parse_object(obj);asm,missing=emit_function(text,fns[FN],rr,FN,anchors);assert not missing
            ob=assemble(asm,'rebase-v26-%d-%s'%(n,label));ld=ob.with_suffix('.ld');elf=ob.with_suffix('.elf')
            ld.write_text('SECTIONS{. = 0x%X; .text : { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) }}\n'%entry+'\n'.join('%s = 0x%X;'%(k,v)for k,v in anchors.items()))
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-o',str(elf),str(ob)],capture_output=True,text=True);assert q.returncode==0,q.stderr
            bound[label]=sections(elf)['.text'][1][:724];assert bound[label]==struct.pack('>181I',*bound_blob(*payload(obj,FN),anchors));links+=1
        assert bound['original']==bound['generated']==bound['generic']
    result=dict(passed=True,words=181,frame=96,direct_words=90,guard_rows=len(new),prior_owner_guards=12,other_raw_and_padded_functions_and_pools_fixed=6,closed_instruction_permutation_and_role_proof=True,symbolic_paths=60,effective_guard_word_rejects=word_rejects,effective_relocation_rejects=relocation_rejects,GNU_links=links,all10_named_bindings_qualified_under_rebases=True,outputs=outputs,guard_SHA256=sha(ledger),raw_SHA256=sha(RAW),source_SHA256=sha(SELECTED),source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
