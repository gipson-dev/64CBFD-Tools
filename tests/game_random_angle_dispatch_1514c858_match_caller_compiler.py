"""Measure the existing C caller with declarations matching the recovered formals."""
from tools.experiments.game_random_angle_dispatch_1514c858_match import *
SRC='src/game/generated_E0F60.c';PARENT='func_150B3AB0'
PROTOTYPE='void func_1514C858(f32, f32, f32, f32, s16, s16, s16, s16, u8, s32, f32, s32, u8);'
def compile_caller(source,label):
    where=O/(label+'-make');target=where/(SRC+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True)
    assert q.returncode==0;qcmds=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')]
    assert len(qcmds)==3 and qcmds[0][0].endswith('/cc')
    command=[source.relative_to(C).as_posix()if x==SRC else x for x in qcmds[0]]
    q=subprocess.run(command,cwd=C,capture_output=True,text=True);(O/(label+'-diagnostics.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    raw=O/(label+'-owner.o');assert not raw.exists();raw.write_bytes((C/command[command.index('-o')+1]).read_bytes())
    data,refs=payload(raw,PARENT);ws=tuple(bound_blob(data,refs,SYMBOLS));truth=struct.unpack('>87I',(R/'conker/conker.us.bin').read_bytes()[0xe0f60:0xe0f60+87*4])
    q=dict(words=len(ws),frame=65536-(ws[0]&65535),direct_words=sum(a==b for a,b in zip(ws,truth)),source_SHA256=sha(source),raw_SHA256=sha(raw),
           differences=[(i,f'{a:08X}',f'{b:08X}')for i,(a,b)in enumerate(zip(ws,truth))if a!=b],executed_command=command,expanded_recipe=qcmds,source_installed=False,matching_credit=0)
    (O/(label+'.json')).write_text(json.dumps(q,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(raw)],text=True));print(json.dumps({k:v for k,v in q.items()if k not in('differences','executed_command','expanded_recipe')}),flush=True);return raw
def main():
    assert not(O/'caller-candidate-v9.json').exists()
    before=compile_caller(B/'conker'/SRC,'caller-baseline-v9')
    old=(B/'conker'/SRC).read_bytes();prototype=b'void func_1514C858(f32, f32, f32, f32, s32, s32, s32, s32, s32, s32, f32, s32, s32);';assert old.count(prototype)==1
    source=O/'caller-candidate-v9.c';assert not source.exists();source.write_bytes(old.replace(prototype,PROTOTYPE.encode()));after=compile_caller(source,'caller-candidate-v9')
    assert same_functions(before,after,(PARENT,))==1 and normalized_pools(before)==normalized_pools(after)
if __name__=='__main__':main()
