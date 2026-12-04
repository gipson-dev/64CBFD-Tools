"""Compile complete actor corner bursts through the real mixed-owner recipe."""
from pathlib import Path
import hashlib,json,os,re,shlex,struct,subprocess,sys
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();BUILD='conker/build/game-actor-corner-burst-1506e0ec-n226-private';B=R/BUILD/'baseline';O=Path(os.environ['CBFD_CORNER_BURST_OUT']).resolve();C=R/'conker';TOOLROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
FN='func_1506E0EC';SRC='conker/src/game_981E0.c';ENTRY=0x1506e0ec;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
DECLS='''extern f32 D_80099D98, D_80099D9C;
s32 func_151875E0(f32, f32, f32, s32, s32, s32, f32, f32);

'''
BODY='/* Emit four corner effects and a quad at the captured actor height.\n * Reload actor and matrix pointers around the callbacks.\n */\nvoid func_1506E0EC(void) {\n    f32 x;\n    f32 y;\n    f32 z;\n    /* Captured effect values and final origins have disjoint lifetimes. */\n    union {\n        struct { f32 extent; f32 effectSecond; f32 effectFirst; f32 height; } transform;\n        struct { f32 originX; f32 originZ; } perimeter;\n    } values;\n    f32 quad[12];\n    f32 *point = quad;\n    f32 *second;\n    f32 *third;\n    f32 *end;\n\n    values.transform.extent = 270.0f;\n    if (D_800D154C->unk1D4 != NULL) {\n        values.transform.effectFirst = D_80099D98;\n        values.transform.effectSecond = D_80099D9C;\n        values.transform.height = D_800D154C->unk180;\n        second = &quad[3];\n        third = &quad[6];\n        end = &quad[12];\n        x = values.transform.extent;\n        z = values.transform.extent;\n        for (; point != end; point += 3) {\n            y = 0.0f;\n            func_150A7960((f32 *)D_800D154C->unk1D4, x, 0.0f, z, &x, &y, &z);\n            point[0] = x;\n            point[1] = values.transform.height;\n            point[2] = z;\n            func_151875E0(x, y, z, 30, 20, 7, values.transform.effectSecond, values.transform.effectFirst);\n            if (point == quad) {\n                x = -values.transform.extent;\n                z = values.transform.extent;\n            } else if (point == second) {\n                x = -values.transform.extent;\n                z = -values.transform.extent;\n            } else if (point == third) {\n                x = values.transform.extent;\n                z = -values.transform.extent;\n            }\n        }\n        values.perimeter.originX = D_800D154C->x_position;\n        values.perimeter.originZ = D_800D154C->z_position;\n        func_151700D8(quad, values.perimeter.originX, values.perimeter.originZ,\n            4, D_800D154C->xz_scale, 0, 4, 4, 0xFF, 0);\n    }\n}'

def recover(body=BODY):
    text=(B/SRC).read_text();assert text.count('s32 '+FN+'();')==1;text=text.replace('s32 '+FN+'();','void '+FN+'(void);')
    marker='/* Non-matching C placeholders for asm/nonmatchings/game_981E0/'+FN+'.s. */';assert text.count(marker)==1;text=text.replace(marker,'\n\n')
    a,b=function_span(text,FN);assert text[a:b]=='s32 '+FN+'() {\n    return 0;\n}';return text[:a]+DECLS+body+text[b:]

def compile_actual(source,label):
    where=O/(label+'-make');target=where/'src/game_981E0.c.o';assert not where.exists();target.parent.mkdir(parents=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);(O/(label+'-dry-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0
    commands=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')];assert len(commands)==5 and commands[1][0].endswith('/cc')
    commands=[[(str(TOOLROOT/a[len('../tools/'):])if a.startswith('../tools/')else a)for a in row]for row in commands]
    pre=commands[0];assert pre[-2]=='>';pre=[source.relative_to(C).as_posix()if a=='src/game_981E0.c'else a for a in pre[:-2]]
    with(C/commands[0][-1]).open('w')as out:q=subprocess.run(pre,cwd=C,stdout=out,stderr=subprocess.PIPE,text=True)
    assert q.returncode==0 and not q.stderr,q.stderr
    args=commands[1];assert all(x in args for x in('-O2','-g3','-mips2','-o32'))and not any('-Wo,'in x for x in args)
    q=subprocess.run(args,cwd=C,capture_output=True,text=True);(O/(label+'-diagnostics.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stdout,q.stderr[-1500:]
    norm=re.sub(r'(?m)^(cfe: (?:Warning|Error) \d+:).*?, line \d+:',r'\1 <source-line>:',q.stderr);(O/(label+'-normalized-diagnostics.txt')).write_text(norm)
    post=[source.relative_to(C).as_posix()if a=='src/game_981E0.c'else a for a in commands[2]];q=subprocess.run(post,cwd=C,capture_output=True,text=True);assert q.returncode==0 and not q.stderr,q.stderr
    (O/(label+'-commands.json')).write_text(json.dumps([pre,args,post,*commands[3:]],indent=2)+'\n');return C/args[args.index('-o')+1]

def screen(body,label):
    path=O/(label+'-source.c');path.write_text(recover(body));raw=compile_actual(path,label);blob,refs=payload(raw,FN);symbols={n:int(n.rsplit('_',1)[1],16)for rr in refs.values()for _,n in rr};words=bound_blob(blob,refs,symbols);truth=struct.unpack('>120I',(O/'original-target.bin').read_bytes())
    row=dict(function=FN,label=label,body_words=len(words),retail_words=120,frame=(-words[0])&65535,direct_same_index_words=sum(a==b for a,b in zip(words,truth)),other_raw_functions_unchanged=same_functions(O/'before-owner.o',raw,{FN}),pools_unchanged=normalized_pools(O/'before-owner.o')==normalized_pools(raw),source_sha256=sha(path),raw_owner_sha256=sha(raw),raw_object=str(raw.relative_to(R)),source_installed=False,matching_credit=0)
    (O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(raw)]));print(json.dumps(row),flush=True);return row

def prepare_run():
    manifest=json.loads(Path(__file__).with_name('game_actor_corner_burst_1506e0ec_manifest.json').read_bytes())
    assert not O.exists() and O.parent==(R/BUILD).resolve()
    for path,allowed in manifest['live_inputs'].items():assert sha(R/path)in allowed,('Live input drift',path)
    for path,digest in manifest['task_files'].items():assert sha(TOOLROOT/path)==digest,('Task drift',path)
    for path,digest in manifest['fixture_files'].items():assert sha(TOOLROOT/path)==digest,('Fixture drift',path)
    O.mkdir()
    original=R/manifest['assembly'];assert sha(original)==manifest['assembly_sha256'];(O/'original-target.s').write_bytes(original.read_bytes())
    rom=(R/'conker/conker.us.bin').read_bytes();data=rom[0x9b59c:0x9b77c];assert hashlib.sha256(data).hexdigest()==manifest['original_body_sha256'];(O/'original-target.bin').write_bytes(data)
    (O/'before-padded-owner.o').write_bytes((B/'conker/build/src/game_981E0.c.o').read_bytes())
    raw=compile_actual(B/SRC,'before');(O/'before-owner.o').write_bytes(raw.read_bytes())
    screen(BODY,'selected');(O/'selected-owner.o').write_bytes((O/'selected-make/src/game_981E0.c.o.compact').read_bytes())
    assert sha(O/'selected-source.c')==manifest['selected_source_sha256']
    assert (O/'before-normalized-diagnostics.txt').read_bytes()==(O/'selected-normalized-diagnostics.txt').read_bytes()
    from tools.tests import game_actor_corner_burst_1506e0ec_objects as objects
    objects.main()
    assert sha(O/'selected-generic.o')==manifest['padded_owner_sha256'] and sha(O/'selected-guards.csv')==manifest['selected_guards_sha256']
if __name__=='__main__':prepare_run()
