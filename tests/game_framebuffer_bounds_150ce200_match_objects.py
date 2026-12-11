"""Prove the three closed guard blocks, literal gate and both full-owner padders."""
from tools.experiments.game_framebuffer_bounds_150ce200_match import *
from collections import Counter
import importlib.util,io
from tools import pad_generated_object as pg,pad_c_object as pc
from tools.experiments.alternative_source_draft_word_screen import emit_function
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
SELECTED=O/'candidate-v19.c';RAW=O/'candidate-v19-owner.o';BASE=O/'baseline-v2-owner.o';ENTRY=0x150ce200
from tools import check_framebuffer_bounds_150ce200_pool as pool

def assemble(text,label):
    s=O/(label+'.s');p=s.with_suffix('.o');assert not s.exists()and not p.exists();s.write_text(text);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',relative(p),relative(s)],cwd=C,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr;return p

def fp_block(ws):
    r={i:('entry-GPR',i)for i in range(32)};r[3]='payload';r[29]='SP';f={i:('entry-FPR',i)for i in range(32)};reads=[];ops=[]
    for w in ws[41:50]:
        op,rs,rt,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;imm=((w&65535)^32768)-32768
        if op==15:r[rt]=(w&65535)<<16
        elif op==49:
            address=r[rs]+imm if isinstance(r[rs],int)else(r[rs],imm);reads.append(address);f[rt]=('initial-memory',address)
        elif op==17 and rs==16 and fn==2:f[fd]=('mul.s',f[fs],f[rt]);ops.append(f[fd])
        else:raise AssertionError(hex(w))
    return r,f,Counter(reads),Counter(ops)

def tail_block(ws):
    r={i:('entry-GPR',i)for i in range(32)};r[0]=0;r[3]='payload';writes=[]
    for w in ws[136:140]:
        op,rs,rt=w>>26,w>>21&31,w>>16&31;imm=w&65535
        if op==9:r[rt]=r[rs]+imm
        elif op==13:r[rt]=('or',r[rs],imm)
        elif op==40:writes.append(((r[rs],imm),r[rt]))
        else:assert op==4 and rs==rt==0
    return r,Counter(writes)

def emit(obj,route,guards,overrides=None,check_pool=True):
    if check_pool and obj!=BASE:pool.verify(obj,O/'pool-manifest-v20.json')
    kw=dict(filename=OWNER,word_patches_path=guards,function_objects=overrides or{})
    return pg.emit_padded_assembly(obj,B/'conker/asm/FB600.s',**kw)if route=='generated'else pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',**kw)

def reject(call):
    try:call()
    except(ValueError,AssertionError):return
    raise AssertionError('Changed input was accepted')

def main():
    dest=O/'objects-v20.json';assert not dest.exists();j=json.loads((O/'candidate-v19.json').read_bytes());assert j['passed']and(j['words'],j['frame'],j['direct_words'])==(148,80,134)
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v20')
    data,refs=payload(RAW,FN);truth,bindings=payload(original,FN);a,b=struct.unpack('>148I',data),struct.unpack('>148I',truth);assert len(data)==len(truth)==592
    differences={i:(x,y)for i,(x,y)in enumerate(zip(a,b))if x!=y or refs.get(i*4,[])!=bindings.get(i*4,[])};assert set(differences)=={10,11,*range(41,50),136,137,139},differences
    assert a[10:13]==(0x90790004,0x9058003b,0x53190004)and b[10:13]==(0x90780004,0x9059003b,0x53190004)
    # T8/T9 are only swapped at their identity loads. Equality is commutative;
    # both volatile values die at the comparison/call and are never public results.
    normalized=dict(SYMBOLS,**{'.rodata':SYMBOLS['D_800A0800']});aw=tuple(bound_blob(data,refs,normalized));bw=tuple(bound_blob(truth,bindings,SYMBOLS));assert fp_block(aw)==fp_block(bw)and tail_block(aw)==tail_block(bw)
    assert same_functions(BASE,RAW,(FN,))==4;oldp=normalized_pools(BASE);newp=normalized_pools(RAW);assert oldp['.rodata']is None and newp['.rodata']==(pool.LITERAL,())and oldp['.data']==newp['.data']
    text,fs,relocs=parse_object(RAW);manifest=dict(raw_text_sha256=hashlib.sha256(text).hexdigest(),raw_owner_functions={n:dict(value=f['value'],size=f['size'],sha256=hashlib.sha256(text[f['value']:f['value']+f['size']]).hexdigest())for n,f in fs.items()},raw_text_relocations={str(at):[list(v)for v in rows]for at,rows in relocs.items()},raw_literal_relocations={str(at):[list(v)for v in rows]for at,rows in relocs.items()if any(n=='.rodata'for _,n in rows)},source_SHA256=sha(SELECTED),raw_body_SHA256=hashlib.sha256(data).hexdigest(),literal_SHA256=hashlib.sha256(pool.LITERAL).hexdigest())
    p=O/'pool-manifest-v20.json';assert not p.exists();p.write_text(json.dumps(manifest,indent=2)+'\n');assert pool.verify(RAW,p)['verified']
    old=(B/'conker/retail_word_patches.us.csv').read_bytes();rows=list(csv.DictReader(old.decode().splitlines()));assert not any(r['function']==FN for r in rows);stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n');rel=lambda v:';'.join(k+':'+n for k,n in v)or'-'
    for i,(x,y)in differences.items():writer.writerow(dict(filename=OWNER,function=FN,offset=hex(4*i),expected=hex(x),replacement=hex(y),expected_relocations=rel(refs.get(i*4,[])),replacement_relocations=rel(bindings.get(i*4,[])),note='Preserve camera bounds identity comparison, independent radius-load schedule and success return; bind verified 291.0f pool to retained D_800A0800 without changing memory operations, expressions, frame or local homes',insert_after='',insert_after_relocations='',omit='false'))
    ledger=O/'proposed-guards-v20.csv';assert not ledger.exists();ledger.write_bytes(old+stream.getvalue().encode());routes={};word_rejects=0
    for route in('generated','generic'):
        prior=assemble(emit(BASE,route,B/'conker/retail_word_patches.us.csv'),'baseline-v20-'+route);assert prior.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
        ref=assemble(emit(BASE,route,B/'conker/retail_word_patches.us.csv',{FN:original}),'reference-v20-'+route);selected=assemble(emit(RAW,route,ledger),'selected-v20-'+route);assert ref.read_bytes()==selected.read_bytes()and payload(selected,FN)==payload(original,FN)and same_functions(prior,selected,(FN,))==4
        assert normalized_pools(selected)==normalized_pools(prior)and all(n!='.rodata'for rows in parse_object(selected)[2].values()for _,n in rows);routes[route]=dict(object=selected.name,SHA256=sha(selected))
        rawtext=sections(RAW)['.text'][1];start=RAW.read_bytes().find(rawtext);assert start>=0
        for i,(x,y)in differences.items():
            changed=bytearray(RAW.read_bytes());offset=start+fs[FN]['value']+i*4;assert struct.unpack_from('>I',changed,offset)[0]==x;struct.pack_into('>I',changed,offset,x^1);bad=O/('bad-word-v20-'+route+'-%d.o'%i);bad.write_bytes(changed);reject(lambda:emit(bad,route,ledger,check_pool=False));word_rejects+=1
    ss,chunk=pool._sections(RAW.read_bytes());section=[s for _,n,s in ss if n=='.rodata'][0];literal_rejects=0
    for i in range(16):
        changed=bytearray(RAW.read_bytes());changed[section[4]+i]^=1;bad=O/('bad-literal-v20-%d.o'%i);bad.write_bytes(changed);reject(lambda:pool.verify(bad,p));literal_rejects+=1
    links=0
    for n,entry in enumerate((0x15008000,0x1f00fff0,0x10018010,0x15007ff0)):
        anchors=dict(D_800A07F0=0x80007ff0+n*0x10000,D_800A0800=0x80018010+n*0x10000,D_80082FA4=0x80028004+n*0x10000,func_15143134=0x15148000+n*0x1000,func_15144CEC=0x15154000+n*0x2000);outputs={}
        for label,obj in(('original',original),('raw',RAW),('generated',O/routes['generated']['object']),('generic',O/routes['generic']['object'])):
            txt,funcs,rels=parse_object(obj);rels={at:[(kind,'D_800A0800'if sym=='.rodata'else sym)for kind,sym in row]for at,row in rels.items()};asm,unresolved=emit_function(txt,funcs[FN],rels,FN,anchors);assert not unresolved;ob=assemble(asm,'rebase-v20-%d-%s'%(n,label));ld=ob.with_suffix('.ld');elf=ob.with_suffix('.elf');ld.write_text('SECTIONS{. = 0x%X; .text : { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug*) }}\n'%entry+'\n'.join('%s = 0x%X;'%(k,v)for k,v in anchors.items()));q=subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-o',str(elf),str(ob)],capture_output=True,text=True);assert q.returncode==0,q.stderr;outputs[label]=sections(elf)['.text'][1][:592];binds=dict(anchors,**{'.rodata':anchors['D_800A0800']});assert outputs[label]==struct.pack('>148I',*bound_blob(*payload(obj,FN),binds));links+=1
        assert outputs['original']==outputs['generated']==outputs['generic']
    result=dict(passed=True,function=FN,raw_words=148,retail_words=148,raw_frame=80,retail_frame=80,direct_words=134,guard_rows=14,identity_register_swap_dead_after_equality=True,closed_radius_memory_multiset_and_ordered_FP_tree_proof=True,closed_success_flag_and_return_value_proof=True,no_calls_inserts_omits_algorithm_or_frame_guards=True,raw_neighbors_fixed=4,padded_neighbors_fixed=4,prior_ledger_bytes_preserved=True,prior_owner_guards=sum(r['filename']==OWNER for r in rows),new_literal_bytes=4,verified_discarded_zero_alignment_bytes=12,retained_retail_pool_symbol='D_800A0800',mandatory_production_pool_gate_required=True,padded_pools_fixed=True,whole_owner_routes=routes,GNU_links=links,effective_word_guard_rejects=word_rejects,effective_literal_and_alignment_rejects=literal_rejects,raw_independent_access_and_delay_schedule_differs=True,raw_full_fault_or_FCSR_parity_not_claimed=True,source_installed=False,matching_credit=0,goal_status='active');dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
