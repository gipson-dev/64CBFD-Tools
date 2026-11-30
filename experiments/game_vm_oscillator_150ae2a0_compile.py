from tools.experiments import game_vm_oscillator_150ae2a0_packet as target_packet
"""Compile the closed generated owner using actual pre/postprocessing and profile."""
from pathlib import Path
import hashlib,json,shlex,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';C=R/'conker'
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_150AE2A0';SOURCE='src/game/generated_DAFA0.c';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def commands(label,has_asm):
    where=O/(label+'-make');target=where/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    args=['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix()]
    if has_asm:args.append('GLOBAL_ASM_C_FILES='+SOURCE)
    args.append(target.relative_to(C).as_posix());q=subprocess.run(args,cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr
    result=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')]
    assert len(result)==(5 if has_asm else 3),(q.stdout,q.stderr)
    result=[[str(target_packet.TOOLROOT/x[9:])if x.startswith('../tools/')else x for x in args]for args in result]
    return result

def compile_actual(source,label,has_asm):
    recipe=commands(label,has_asm);args=recipe[1 if has_asm else 0];assert args[0].endswith('/cc')and '-O2'in args and '-g3'in args and '-mips2'in args and '-o32'in args
    executed=[];log=''
    for step in recipe[:3 if has_asm else 1]:
        step=[source.relative_to(C).as_posix()if x==SOURCE else x for x in step];executed.append(step)
        if '>'in step:
            assert step[-2]=='>'
            with(C/step[-1]).open('wb')as output:q=subprocess.run(step[:-2],cwd=C,stdout=output,stderr=subprocess.PIPE)
            log+=q.stderr.decode();assert q.returncode==0,log
        else:
            q=subprocess.run(step,cwd=C,capture_output=True,text=True);log+=q.stdout+q.stderr;assert q.returncode==0,log
    (O/(label+'-diagnostics.txt')).write_text(log);(O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=recipe,executed_raw_stages=executed),indent=2)+'\n')
    raw=C/args[args.index('-o')+1];return raw

def evaluate(source,label,has_asm=True):
    raw=compile_actual(source,label,has_asm);frozen=O/(label+'-owner.o');assert not frozen.exists();frozen.write_bytes(raw.read_bytes())
    if not has_asm:return frozen
    d,refs=payload(frozen,FN);symbols={n:0x15047d60 if n=='sinf'else int(n.removesuffix('_game').rsplit('_',1)[1],16)for rows in refs.values()for _,n in rows};words=bound_blob(d,refs,symbols);truth=struct.unpack('>47I',(O/'original-function.bin').read_bytes())
    text,functions,relocs=parse_object(frozen)
    q=dict(words=len(words),frame=(-words[0])&65535,direct_words=sum(a==b for a,b in zip(words,truth)),differences=[(i,f'{a:08X}',f'{b:08X}')for i,(a,b)in enumerate(zip(words,truth))if a!=b],functions={n:v['size']//4 for n,v in functions.items()},pools=repr(normalized_pools(frozen)),source_SHA256=sha(source),raw_SHA256=sha(frozen),source_installed=target_packet.installed(),matching_credit=0)
    (O/(label+'.json')).write_text(json.dumps(q,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(frozen)],text=True));print(json.dumps(q),flush=True);return frozen
if __name__=='__main__':
    assert json.loads((O/'caller-audit.json').read_bytes())['supported_ABI']=='s32(PlanarOscillatorActor150AE2A0 *)'
    evaluate(O/'before-source.c','before',False);evaluate(O/'selected.c','selected')
