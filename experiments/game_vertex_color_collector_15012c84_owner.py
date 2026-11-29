"""Both complete-owner padders, all three neighbors and unchanged actual Make."""
from pathlib import Path
from tools.experiments import game_vertex_color_collector_15012c84_packet as target_packet
import hashlib,json,shlex,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';C=R/'conker'
from tools import pad_generated_object as generated
sys.modules['pad_generated_object']=generated
from tools import pad_c_object as generic
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.game_owner_pool import normalized_pools
from tools.experiments.game_vertex_color_collector_15012c84_programs import *
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,obj):
    s=obj.with_suffix('.s');s.write_text(text);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(s)],capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
def main():
    target_packet.prepare()
    streams();raw=O/'selected-owner.o';before=O/'before-owner.o';retail=B/'conker/asm/3FC60.s';guards=B/'conker/retail_word_patches.us.csv'
    assert sha(R/'conker/retail_word_patches.us.csv')==sha(guards)
    assert same_functions(before,raw,(FN,))==3 and normalized_pools(before)==normalized_pools(raw)
    src=(O/'original-function.s').read_text();a=src.index('glabel '+FN+'\n')+len('glabel '+FN+'\n');z=src.index('endlabel '+FN,a)
    original=O/'independent-original-target.o';assemble('.set noat\n.set noreorder\n.text\n.align 2\n.globl '+FN+'\n.type '+FN+',@function\n'+FN+':\n'+src[a:z]+'\n.size '+FN+',.-'+FN+'\n',original)
    for phase,obj in [('before',before),('proposed',raw)]:
        for kind in ['generic','generated']:
            text=generic.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards)if kind=='generic'else generated.emit_padded_assembly(obj,retail,filename=OWNER,word_patches_path=guards)
            p=O/(phase+'-'+kind+'.o');assemble(text,p)
            if phase=='before':assert p.read_bytes()==(B/'conker/build/src/game/generated_3FC60.c.o').read_bytes()
            else:
                d,rr=payload(p,FN);assert len(d)==596 and bound_blob(d,rr,SYMBOLS)==streams()[0]
                assert same_functions(O/('before-'+kind+'.o'),p,(FN,))==3
        assert(O/(phase+'-generic.o')).read_bytes()==(O/(phase+'-generated.o')).read_bytes()
    text=generic.emit_padded_assembly(before,B/'conker/retail_layout.us.txt',OWNER,function_objects={FN:original},word_patches_path=guards);independent=O/'independent-original-owner.o';assemble(text,independent);assert independent.read_bytes()==(O/'proposed-generic.o').read_bytes()
    commands=json.loads((O/'selected-commands.json').read_bytes())['expanded_frozen_recipe'];recipes=[]
    for args in commands:
        args=[(O/'selected.c').relative_to(C).as_posix()if x=='src/game/generated_3FC60.c'else str(target_packet.TOOLROOT/x[9:])if x.startswith('../tools/')else x for x in args];recipes.append(shlex.join(args))
    mk=O/'actual-recipe.mk';mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+s+'\n'for s in recipes))
    q=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=C,capture_output=True,text=True);(O/'actual-Make.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stderr,q.stderr
    target=O/'selected-make/src/game/generated_3FC60.c.o';assert target.read_bytes()==(O/'proposed-generic.o').read_bytes()
    fresh=O/'selected-make/src/game/generated_3FC60.c.o.compact';assert same_functions(raw,fresh)==4 and normalized_pools(raw)==normalized_pools(fresh)
    a,b=sections(raw),sections(fresh);assert set(a)==set(b)and all(a[n]==b[n]for n in a if n!='.mdebug')
    q=dict(body_words=149,slot_words=149,alignment_words=0,frame=0,direct_words=149,new_guards=0,insertions=0,omissions=0,all3_raw_and_padded_neighbors_unchanged=True,pools_unchanged=True,prior_guard_bytes_unchanged=True,both_padders_equal=True,actual_Make_commands=3,profile='unchanged O2 without g3',independent_original_ASM_reference_equal=True,padded_sha256=sha(target),source_installed=False,matching_credit=0)
    (O/'owner.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
