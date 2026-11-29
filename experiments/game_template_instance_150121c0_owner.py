"""Whole owner padders, explicit caller prototype and actual Make recipe."""
from pathlib import Path
from tools.experiments import game_template_instance_150121c0_packet as target_packet
import csv,hashlib,io,json,shlex,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';C=R/'conker'
from tools import pad_generated_object as generated
sys.modules['pad_generated_object']=generated
from tools import pad_c_object as generic
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows
from tools.tests.game_owner_pool import normalized_pools
from tools.experiments.game_template_instance_150121c0_compile import compile_actual
from tools.experiments.game_template_instance_150121c0_programs import *
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,obj):
    src=obj.with_suffix('.s');src.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
def main():
    target_packet.prepare()
    streams();raw=O/'selected-owner-provider-abi.o';before=O/'before-owner.o'
    src=(O/'original-function.s').read_text();a=src.index('glabel '+FN+'\n')+len('glabel '+FN+'\n');z=src.index('endlabel '+FN,a)
    original=O/'independent-original-target.o';assemble('.set noat\n.set noreorder\n.text\n.align 2\n.globl '+FN+'\n.type '+FN+',@function\n'+FN+':\n'+src[a:z]+'\n.size '+FN+',.-'+FN+'\n',original)
    blob,refs=payload(raw,FN);truth,desired=payload(original,FN);assert len(blob)==len(truth)==420
    old=(B/'conker/retail_word_patches.us.csv').read_bytes();existing=list(csv.DictReader(io.StringIO(old.decode())));assert not any(r['function']==FN for r in existing)
    spec=lambda rs:';'.join(k+':'+n for k,n in rs)or '-';rows=[]
    for i,(w,t)in enumerate(zip(struct.unpack('>105I',blob),struct.unpack('>105I',truth))):
        br,ar=refs.get(i*4,[]),desired.get(i*4,[])
        if w==t and br==ar:continue
        rows.append(dict(filename=OWNER,function=FN,offset=hex(i*4),expected=f'0x{w:08X}',replacement=f'0x{t:08X}',expected_relocations=spec(br),replacement_relocations=spec(ar),note='Swap independent matrix-template address completion and byte-index initialization; physical frame and descriptor bytes emit directly',insert_after='',insert_after_relocations='',omit='false'))
    assert len(rows)==2 and [r['offset']for r in rows]==['0x158','0x15c']
    def manifest(path,rs):
        s=io.StringIO(newline='');w=csv.DictWriter(s,fieldnames=list(existing[0]),lineterminator='\r\n'if b'\r\n'in old else'\n');w.writerows(rs);path.write_bytes(old+s.getvalue().encode())
    guards=O/'proposed-guards.csv';manifest(guards,rows);(O/'proposed-guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n')
    layout=generic.load_layout(B/'conker/retail_layout.us.txt',OWNER);assert len(layout)==1
    reference=O/'retail-owner-reference.s';reference.write_text((O/'original-function.s').read_text())
    outputs=[]
    for phase,obj,mf in [('before',before,B/'conker/retail_word_patches.us.csv'),('proposed',raw,guards)]:
        for kind in ['generic','generated']:
            s=generic.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=mf)if kind=='generic'else generated.emit_padded_assembly(obj,reference,filename=OWNER,word_patches_path=mf)
            p=O/(phase+'-'+kind+'.o');assemble(s,p)
            if phase=='before':assert p.read_bytes()==(B/'conker/build/src/game_3F670.c.o').read_bytes()
            else:
                d,rr=payload(p,FN);assert len(d)in(420,432);assert bytes().join(struct.pack('>I',x)for x in bound_blob(d,rr,SYMBOLS))==(O/('original-function.bin'if len(d)==420 else'original-slot.bin')).read_bytes()
        assert(O/(phase+'-generic.o')).read_bytes()==(O/(phase+'-generated.o')).read_bytes();outputs.append(sha(O/(phase+'-generic.o')))
    controls=[]
    for label,key,value in [('stale-word','expected','0x00008825'),('stale-binding','expected_relocations','R_MIPS_LO16:D_80096550')]:
        bad=[dict(r)for r in rows];bad[0][key]=value;p=O/(label+'.csv');manifest(p,bad)
        for kind in ['generic','generated']:
            try:
                if kind=='generic':generic.emit_padded_assembly(raw,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=p)
                else:generated.emit_padded_assembly(raw,reference,filename=OWNER,word_patches_path=p)
            except ValueError:controls.append([label,kind])
            else:raise AssertionError(('bad guard accepted',label,kind))
    text=generic.emit_padded_assembly(before,B/'conker/retail_layout.us.txt',OWNER,function_objects={FN:original},word_patches_path=B/'conker/retail_word_patches.us.csv')
    p=O/'independent-original-owner.o';assemble(text,p);assert p.read_bytes()==(O/'proposed-generic.o').read_bytes()
    caller='game_36680';s=(B/('conker/src/'+caller+'.c')).read_text();decl='void func_150121C0(s32 sourceWord);\n'
    cp=O/'selected-caller.c';cp.write_text(s.replace('void func_150097CC(',decl+'\nvoid func_150097CC(',1))
    ca=compile_actual(B/('conker/src/'+caller+'.c'),'caller-before',caller);cb=compile_actual(cp,'caller-selected',caller)
    count=same_functions(ca,cb);assert normalized_pools(ca)==normalized_pools(cb)
    from tools.experiments.game_actor_classifier_candidates import sections
    sa,sb=sections(ca),sections(cb);assert set(sa)==set(sb)
    changed=[n for n in sa if sa[n]!=sb[n]]
    (O/'caller-raw-section-delta.json').write_text(json.dumps(changed)+'\n')
    assert changed==['.mdebug'],changed
    calltext=generic.emit_padded_assembly(cb,B/'conker/retail_layout.us.txt',caller,word_patches_path=B/'conker/retail_word_patches.us.csv');callobj=O/'caller-padded.o';assemble(calltext,callobj)
    assert callobj.read_bytes()==(B/('conker/build/src/'+caller+'.c.o')).read_bytes()
    commands=json.loads((O/'selected-commands.json').read_bytes())['expanded_frozen_recipe'];recipe=[]
    for args in commands:
        args=[(O/'selected.c').relative_to(C).as_posix()if x=='src/'+OWNER+'.c'else guards.relative_to(C).as_posix()if x=='retail_word_patches.us.csv'else str(target_packet.TOOLROOT/x[9:])if x.startswith('../tools/')else x for x in args];recipe.append(shlex.join(args))
    mk=O/'actual-recipe.mk';mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+x+'\n'for x in recipe))
    q=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=C,capture_output=True,text=True);(O/'actual-Make.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stderr,q.stderr
    target=O/'selected-make/src/game_3F670.c.o';assert target.read_bytes()==(O/'proposed-generic.o').read_bytes()
    fresh=O/'selected-make/src/game_3F670.c.o.compact'
    assert same_functions(raw,fresh)==1 and normalized_pools(raw)==normalized_pools(fresh)
    sr,sf=sections(raw),sections(fresh);assert set(sr)==set(sf)
    assert all(sr[n]==sf[n]for n in sr if n!='.mdebug'), 'Actual raw code/relocations/ABI sections changed'

    q=dict(body_words=105,slot_words=108,alignment_words=3,frame=184,direct_words=103,guard_rows=2,relocation_moves=1,insertions=0,omissions=0,caller_raw_functions_and_pools_unchanged=True,caller_raw_changed_sections=changed,caller_functions=count,caller_padded_owner_bytes_unchanged=True,both_padders_equal=True,actual_Make_commands=3,independent_original_ASM_reference_equal=True,effective_guard_controls=controls,padded_sha256=sha(target),source_installed=False,matching_credit=0)
    (O/'owner.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__': main()
