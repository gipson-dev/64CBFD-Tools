"""Prove the closed scheduling block and qualify both existing padders."""
from tools.experiments.game_oscillation_envelope_1512d748_match import *
from collections import Counter
from tools import pad_generated_object as pg,pad_c_object as pc
from tools.experiments.alternative_source_draft_word_screen import emit_function
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
SELECTED=O/'candidate-v55.c';RAW=O/'candidate-v55-owner.o';BASE=O/'baseline-v2-owner.o';ENTRY=0x1512d748

def assemble(text,label):
    s=O/(label+'.s');p=s.with_suffix('.o');assert not s.exists()and not p.exists();s.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',relative(p),relative(s)],cwd=C,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr;return p

def symbolic(ws):
    r={0:('bits',0),2:'record',6:'mode',29:'private-SP'};f={i:('entry-FPR',i)for i in range(32)};m={};reads=[];writes=[];ops=[]
    for w in ws[111:140]:
        op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        imm=((w&65535)^32768)-32768
        if op in(49,57,43):
            address=(r[rs],imm);assert address[0]in('record','private-SP')
            if op==49:f[rt]=m.get(address,('initial-memory',address));reads.append(address)
            else:
                value=f[rt]if op==57 else r[rt];m[address]=value;writes.append(address)
        elif op==17 and rs==4:
            assert rt==0;f[rd]=r[0]
        elif op==17 and rs==16:
            assert fn in(0,1,3);value=({0:'add.s',1:'sub.s',3:'div.s'}[fn],f[rd],f[rt]);f[fd]=value;ops.append(value)
        else:raise AssertionError(hex(w))
    return m,Counter(reads),Counter(writes),Counter(ops)

def emit(obj,route,guards,overrides=None):
    kw=dict(filename=OWNER,word_patches_path=guards,function_objects=overrides or{})
    return pg.emit_padded_assembly(obj,B/'conker/asm/15ABA0.s',**kw)if route=='generated'else pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',**kw)

def main():
    dest=O/'objects-v57.json';assert not dest.exists()
    j=json.loads((O/'candidate-v55.json').read_bytes());assert j['words']==142 and j['frame']==16 and j['direct_words']==117
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v57')
    data,refs=payload(RAW,FN);truth,bindings=payload(original,FN);assert refs==bindings and len(data)==len(truth)==568
    a,b=struct.unpack('>142I',data),struct.unpack('>142I',truth)
    differences={i:(x,y)for i,(x,y)in enumerate(zip(a,b))if x!=y};assert len(differences)==25 and min(differences)==111 and max(differences)==137
    assert a[:111]==b[:111]and a[138:]==b[138:]and all(i*4 not in refs for i in differences)
    assert symbolic(a)==symbolic(b),'Closed block changed values, memory operations or floating expression trees'
    assert same_functions(BASE,RAW,(FN,))==2 and normalized_pools(BASE)==normalized_pools(RAW)
    old=(B/'conker/retail_word_patches.us.csv').read_bytes();rows=list(csv.DictReader(old.decode().splitlines()));assert not any(r['function']==FN for r in rows)
    import io
    out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
    for i,(x,y)in differences.items():writer.writerow(dict(filename=OWNER,function=FN,offset=hex(4*i),expected=hex(x),replacement=hex(y),expected_relocations='-',replacement_relocations='-',note='Schedule the closed oscillation-envelope calculation and allocate its temporary float registers; preserve all expression trees, storage widths, frame and initialized SP+4 lifetime',insert_after='',insert_after_relocations='',omit='false'))
    ledger=O/'proposed-guards-v57.csv';assert not ledger.exists();ledger.write_bytes(old+out.getvalue().encode())
    routes={};rejects=0
    for route in('generated','generic'):
        prior=assemble(emit(BASE,route,B/'conker/retail_word_patches.us.csv'),'baseline-v57-'+route);assert prior.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
        ref=assemble(emit(BASE,route,B/'conker/retail_word_patches.us.csv',{FN:original}),'reference-v57-'+route)
        selected=assemble(emit(RAW,route,ledger),'selected-v57-'+route)
        assert ref.read_bytes()==selected.read_bytes()and payload(selected,FN)==payload(original,FN)and same_functions(prior,selected,(FN,))==2
        routes[route]=dict(object=selected.name,SHA256=sha(selected))
        for i,(x,y)in differences.items():
            changed=bytearray(RAW.read_bytes());_,fs,_=parse_object(RAW);rawtext=sections(RAW)['.text'][1];start=RAW.read_bytes().find(rawtext);assert start>=0
            offset=start+fs[FN]['value']+i*4;assert struct.unpack_from('>I',changed,offset)[0]==x
            struct.pack_into('>I',changed,offset,x^1);bad=O/('bad-v57-'+route+'-%d.o'%i);bad.write_bytes(changed)
            try:emit(bad,route,ledger)
            except (ValueError,AssertionError):rejects+=1
            else:raise AssertionError('Guard accepted changed input word')
    links=0
    for n,entry in enumerate((0x15008000,0x1f00fff0,0x10018010,0x15007ff0)):
        anchors={'D_800DC2C0':0x80007ff0+n*0x10000,'D_800895D0':0x80018010+n*0x10000};outputs={}
        for label,obj in(('original',original),('raw',RAW),('generated',O/routes['generated']['object']),('generic',O/routes['generic']['object'])):
            text,fs,relocs=parse_object(obj);asm,unresolved=emit_function(text,fs[FN],relocs,FN,anchors);assert not unresolved
            p=assemble(asm,'rebase-v57-%d-%s'%(n,label));ld=p.with_suffix('.ld');elf=p.with_suffix('.elf')
            ld.write_text('SECTIONS{. = 0x%X; .text : { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) }}\n'%entry+'\n'.join('%s = 0x%X;'%(k,v)for k,v in anchors.items()))
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-o',str(elf),str(p)],capture_output=True,text=True);assert q.returncode==0,q.stderr
            outputs[label]=sections(elf)['.text'][1][:568];assert outputs[label]==struct.pack('>142I',*bound_blob(*payload(obj,FN),anchors));links+=1
        assert outputs['original']==outputs['generated']==outputs['generic']
        fixed=bytearray(outputs['raw'])
        for i,(x,y)in differences.items():assert struct.unpack_from('>I',fixed,i*4)[0]==x;struct.pack_into('>I',fixed,i*4,y)
        assert bytes(fixed)==outputs['original']
    row=dict(passed=True,function=FN,raw_words=142,retail_words=142,raw_frame=16,retail_frame=16,direct_words=117,guard_rows=25,closed_symbolic_value_memory_multiset_and_FP_expression_tree_proof=True,guard_region_words=[111,137],initialized_sustain_SP_offset=4,no_calls_inserts_omits_algorithm_or_frame_guards=True,raw_neighbors_fixed=2,padded_neighbors_fixed=2,pools_fixed=True,prior_ledger_bytes_preserved=True,prior_owner_guards=0,whole_owner_routes=routes,GNU_links=links,effective_guard_corruption_rejects=rejects,raw_independent_access_scheduling_differs_from_retail=True,raw_full_fault_or_FCSR_parity_not_claimed=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
