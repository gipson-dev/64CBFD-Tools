"""Complete generated owner under its exact existing O2 Make profile."""
from pathlib import Path
from tools.experiments import game_vertex_color_collector_15012c84_packet as target_packet
import hashlib,json,shlex,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';C=R/'conker'
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
FN='func_15012C84';OWNER='generated_3FC60';SOURCE='src/game/generated_3FC60.c'
def compile_actual(source,label):
    where=O/(label+'-make');target=where/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr
    commands=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')];commands=[[str(target_packet.TOOLROOT/x[9:])if x.startswith("../tools/")else x for x in args]for args in commands];assert len(commands)==3,commands
    args=[source.relative_to(C).as_posix()if x==SOURCE else x for x in commands[0]];assert '-O2'in args and '-g3'not in args
    q=subprocess.run(args,cwd=C,capture_output=True,text=True);(O/(label+'-diagnostics.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    raw=C/args[args.index('-o')+1];(O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=commands,executed_raw_stages=[args]),indent=2)+'\n');return raw
def main():
    target_packet.prepare()
    s=(O/'before-source.c').read_text();stub='s32 func_15012C84() {\n    return 0;\n}';assert s.count(stub)==1
    decl='extern EnvironmentColorBytes *D_800BE510[];\nextern u16 D_800BE528;\n'
    body='''/* Append each vertex RGB triplet; keep the destination and cursor reads fresh. */
void func_15012C84(const Vtx *vertices, u32 count) {
    u32 index;
    for (index = 0; index < count; index++) {
        D_800BE510[0][D_800BE528].red = vertices[index].v.cn[0];
        D_800BE510[0][D_800BE528].green = vertices[index].v.cn[1];
        D_800BE510[0][D_800BE528].blue = vertices[index].v.cn[2];
        D_800BE528++;
    }
}'''
    selected=O/'selected.c';assert not selected.exists();selected.write_text(s.replace(stub,body).replace('extern EnvironmentColorBytes D_800BE530[];','extern EnvironmentColorBytes D_800BE530[];\n'+decl,1))
    before=compile_actual(O/'before-source.c','before');raw=compile_actual(selected,'selected')
    for src,dst in [(before,O/'before-owner.o'),(raw,O/'selected-owner.o')]:assert not dst.exists();dst.write_bytes(src.read_bytes())
    d,refs=payload(raw,FN);symbols={n:int(n.rsplit('_',1)[1],16)for rr in refs.values()for _,n in rr};words=bound_blob(d,refs,symbols);truth=struct.unpack('>149I',(O/'original-function.bin').read_bytes())
    assert same_functions(before,raw,(FN,))==3 and normalized_pools(before)==normalized_pools(raw)
    q=dict(words=len(words),frame=0,direct_words=sum(a==b for a,b in zip(words,truth)),differences=[(i,f'{a:08X}',f'{b:08X}')for i,(a,b)in enumerate(zip(words,truth))if a!=b],all3_neighbors_and_pools_unchanged=True,source_SHA256=hashlib.sha256(selected.read_bytes()).hexdigest(),raw_SHA256=hashlib.sha256(raw.read_bytes()).hexdigest(),source_installed=False,matching_credit=0)
    (O/'selected.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
