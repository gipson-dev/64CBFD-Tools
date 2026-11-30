from tools.experiments import game_ground_effect_dispatch_151925c4_packet as target_packet
"""Compile the complete generated owner with its frozen actual O2 recipe."""
from pathlib import Path
import hashlib,json,shlex,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';C=R/'conker'
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows,same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_151925C4';SOURCE='src/game/generated_1BF090.c';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
symbol_table={n:v[1]for _,n,v,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}
symbol_table['.rodata']=symbol_table['jtbl_800A811C']
def commands(label):
    where=O/(label+'-make');target=where/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    args=['make','-f',str(O/'qualified-Makefile')if(O/'qualified-Makefile').exists()else str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()]
    p=subprocess.run(args,cwd=C,capture_output=True,text=True);assert p.returncode==0,p.stderr
    recipe=[shlex.split(s)for s in p.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')];assert len(recipe)==3,recipe
    recipe=[[str(target_packet.TOOLROOT/x[9:])if x.startswith('../tools/')else x for x in args]for args in recipe]
    return recipe
def evaluate(source,label):
    recipe=commands(label)
    step=[source.relative_to(C).as_posix()if s==SOURCE else s for s in recipe[0]]
    assert step[0].endswith('/cc')and all(x in step for x in ('-O2','-g3','-mips2','-o32'))
    p=subprocess.run(step,cwd=C,capture_output=True,text=True);(O/(label+'-diagnostics.txt')).write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
    raw=O/(label+'-owner.o');assert not raw.exists();raw.write_bytes((C/step[step.index('-o')+1]).read_bytes());blob,refs=payload(raw,FN);words=bound_blob(blob,refs,symbol_table);truth=struct.unpack('>110I',(O/'original-function.bin').read_bytes())
    _,functions,_=parse_object(raw);q=dict(function=FN,raw_words=len(words),frame=-(words[0]&65535)+65536 if words[0]>>16==0x27bd and words[0]&0x8000 else 0,direct_words=sum(a==b for a,b in zip(words,truth)),differences=[(i,f'{a:08X}',f'{b:08X}')for i,(a,b)in enumerate(zip(words,truth))if a!=b],functions={n:v['size']//4 for n,v in functions.items()},pools=repr(normalized_pools(raw)),source_sha256=sha(source),object_sha256=sha(raw),source_installed=target_packet.installed(),matching_credit=0)
    (O/(label+'.json')).write_text(json.dumps(q,indent=2)+'\n');(O/(label+'-commands.json')).write_text(json.dumps(dict(frozen_expanded_recipe=recipe,executed_raw_stages=[step]),indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(raw)],text=True));print(json.dumps({k:q[k]for k in('function','raw_words','frame','direct_words','differences')}),flush=True);return raw
if __name__=='__main__':evaluate(O/sys.argv[2],sys.argv[1])
