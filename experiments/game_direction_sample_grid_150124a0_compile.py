"""Private complete owner experiment; preserve the recorded Make profile."""
from pathlib import Path
from tools.experiments import game_direction_sample_grid_150124a0_packet as target_packet
import hashlib,json,shlex,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';C=R/'conker'
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
FN='func_150124A0';SOURCE='src/game_3F820.c'
def compile_actual(source,label):
    where=O/(label+'-make');target=where/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr
    commands=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')];commands=[[str(target_packet.TOOLROOT/x[9:])if x.startswith("../tools/")else x for x in args]for args in commands];assert len(commands)==3,commands
    args=[source.relative_to(C).as_posix()if x==SOURCE else x for x in commands[0]];assert '-O2'in args and '-g3'in args
    if label.endswith('-nog3'):args.remove('-g3')
    q=subprocess.run(args,cwd=C,capture_output=True,text=True);(O/(label+'-diagnostics.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    raw=C/args[args.index('-o')+1];(O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=commands,executed_raw_stages=[args]),indent=2)+'\n');return raw
def evaluate(source,label):
    raw=compile_actual(source,label);frozen=O/(label+'-owner.o');assert not frozen.exists();frozen.write_bytes(raw.read_bytes())
    d,refs=payload(frozen,FN);symbols={n:(0x22ec0 if n=='memcpy' else int(n.rsplit('_',1)[1],16))for rr in refs.values()for _,n in rr};words=bound_blob(d,refs,symbols);truth=struct.unpack('>157I',(O/'original-function.bin').read_bytes())
    q=dict(words=len(words),frame=(-words[0])&65535,direct_words=sum(a==b for a,b in zip(words,truth)),differences=[(i,f'{a:08X}',f'{b:08X}')for i,(a,b)in enumerate(zip(words,truth))if a!=b],source_SHA256=hashlib.sha256(source.read_bytes()).hexdigest(),raw_SHA256=hashlib.sha256(frozen.read_bytes()).hexdigest(),source_installed=False,matching_credit=0)
    (O/(label+'.json')).write_text(json.dumps(q,indent=2)+'\n')
    (O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(frozen)],text=True))
    print(json.dumps({k:v for k,v in q.items()if k!='differences'}),flush=True)
    return frozen
if __name__=='__main__':
    s=(O/'before-source.c').read_text();stub='s32 func_150124A0() {\n    return 0;\n}';assert s.count(stub)==1
    body=(O/'body.c').read_text();decl=(O/'declarations.c').read_text()
    selected=O/'selected.c';assert not selected.exists();selected.write_text(s.replace(stub,body).replace('s32 func_150124A0();',decl+'\nvoid func_150124A0(void);'))
    before=compile_actual(O/'before-source.c','before');(O/'before-owner.o').write_bytes(before.read_bytes())
    after=evaluate(selected,'selected');assert same_functions(O/'before-owner.o',after,(FN,))==2 and normalized_pools(O/'before-owner.o')==normalized_pools(after)
