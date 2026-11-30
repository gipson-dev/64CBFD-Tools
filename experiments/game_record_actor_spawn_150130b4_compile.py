from tools.experiments import game_record_actor_spawn_150130b4_packet as target_packet
"""Private complete-owner IDO screen from the frozen production recipe."""
from pathlib import Path
import hashlib,json,shlex,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';C=R/'conker'
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
FN='func_150130B4';SOURCE='src/game_40490.c'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def compile_actual(source,label):
    where=O/(label+'-make');target=where/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True)
    assert q.returncode==0,q.stderr
    commands=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')]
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
    d,refs=payload(frozen,FN);special={'memcpy':0x10022ec0,'sinf':0x15047d60,'cosf':0x15047c00,'osGetCount':0x10024770,'.rodata':0x800965E4};symbols={n:special[n]if n in special else int(n.removesuffix('_game').rsplit('_',1)[1],16)for rr in refs.values()for _,n in rr}
    symbols['.rodata']=0x800965E4
    words=bound_blob(d,refs,symbols);truth=struct.unpack('>406I',(O/'original-function.bin').read_bytes())
    q=dict(words=len(words),frame=(-words[0])&65535,direct_words=sum(a==b for a,b in zip(words,truth)),differences=[(i,f'{a:08X}',f'{b:08X}')for i,(a,b)in enumerate(zip(words,truth))if a!=b],source_SHA256=sha(source),raw_SHA256=sha(frozen),source_installed=target_packet.installed(),matching_credit=0)
    (O/(label+'.json')).write_text(json.dumps(q,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(frozen)],text=True))
    print(json.dumps({k:v for k,v in q.items()if k!='differences'}),flush=True);return frozen

if __name__=='__main__':
    assert json.loads((O/'caller-audit.json').read_bytes())['supported_ABI']=='s32(DispatchRecord40490 *)'
    s=(O/'before-source.c').read_text();stub='s32 func_150130B4() {\n    return 0;\n}';assert s.count(stub)==1
    decl=(O/'declarations.c').read_text();body=(O/'body.c').read_text()
    s=s.replace('/* Generated placeholder declarations. */',decl+'\n/* Generated placeholder declarations. */',1)
    s=s.replace('s32 func_150130B4();','s32 func_150130B4(DispatchRecord40490 *record);')
    s=s.replace('/* Non-matching C placeholders for asm/nonmatchings/game_40490/func_150130B4.s. */\n','').replace(stub,body)
    s=s.replace('// requires jump table\n','')
    selected=O/'selected.c';assert not selected.exists();selected.write_text(s.rstrip()+'\n')
    raw_before=compile_actual(O/'before-source.c','before');before=O/'before-owner.o';assert not before.exists();before.write_bytes(raw_before.read_bytes())
    after=evaluate(selected,'selected');assert same_functions(before,after,(FN,))==31 and normalized_pools(before)==normalized_pools(after)
    q=dict(unchanged_raw_neighbors=31,pools_unchanged=True,source_installed=target_packet.installed(),matching_credit=0)
    (O/'raw-owner-audit.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
