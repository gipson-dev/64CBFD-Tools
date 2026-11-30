"""Private complete-owner IDO screen from the frozen production recipe."""
from tools.experiments import game_record_six_part_effect_15014b60_packet as target_packet
from pathlib import Path
import hashlib,json,shlex,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';C=R/'conker'
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
FN='func_15014B60';SOURCE='src/game_40490.c'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def compile_actual(source,label):
    where=O/(label+'-make');target=where/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True)
    assert q.returncode==0,q.stderr
    commands=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')]
    commands=[[str(target_packet.TOOLROOT/x[9:])if x.startswith("../tools/")else x for x in args]for args in commands]
    assert len(commands)==5 and commands[1][0].endswith('/cc'),commands
    # Preserve this owner's two unrelated GLOBAL_ASM entries through the
    # production preprocessor, compiler and postprocessor stages.
    pre=[source.relative_to(C).as_posix()if x==SOURCE else x for x in commands[0]]
    assert pre[-2]=='>'
    log=''
    with(C/pre[-1]).open('wb')as output:
        q=subprocess.run(pre[:-2],cwd=C,stdout=output,stderr=subprocess.PIPE)
    log+=q.stderr.decode();assert q.returncode==0,log
    args=commands[1]
    assert '-O2'in args and '-g3'in args
    q=subprocess.run(args,cwd=C,capture_output=True,text=True)
    log+=q.stdout+q.stderr;assert q.returncode==0,log
    post=[source.relative_to(C).as_posix()if x==SOURCE else x for x in commands[2]]
    q=subprocess.run(post,cwd=C,capture_output=True,text=True);log+=q.stdout+q.stderr
    (O/(label+'-diagnostics.txt')).write_text(log);assert q.returncode==0,log
    raw=C/args[args.index('-o')+1]
    (O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=commands,executed_raw_stages=[pre,args,post]),indent=2)+'\n')
    return raw
def evaluate(source,label):
    raw=compile_actual(source,label);frozen=O/(label+'-owner.o');assert not frozen.exists();frozen.write_bytes(raw.read_bytes())
    d,refs=payload(frozen,FN);special={'memcpy':0x10022ec0,'sinf':0x15047d60,'cosf':0x15047c00,'osGetCount':0x10024770};symbols={n:special[n]if n in special else int(n.rsplit('_',1)[1],16)for rr in refs.values()for _,n in rr}
    words=bound_blob(d,refs,symbols);truth=struct.unpack('>259I',(O/'original-function.bin').read_bytes())
    q=dict(words=len(words),frame=(-words[0])&65535,direct_words=sum(a==b for a,b in zip(words,truth)),differences=[(i,f'{a:08X}',f'{b:08X}')for i,(a,b)in enumerate(zip(words,truth))if a!=b],source_SHA256=sha(source),raw_SHA256=sha(frozen),source_installed=target_packet.installed(),matching_credit=0)
    (O/(label+'.json')).write_text(json.dumps(q,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(frozen)],text=True))
    print(json.dumps({k:v for k,v in q.items()if k!='differences'}),flush=True);return frozen
