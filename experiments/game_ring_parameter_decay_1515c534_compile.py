"""Unchanged full-owner Make profile; run raw compiler stages privately."""
from pathlib import Path
from tools.experiments import game_ring_parameter_decay_1515c534_packet as target_packet
import hashlib,json,re,shlex,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';C=R/'conker'
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
FN='func_1515C534';OWNER='game_1897A0';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def compile_actual(source,label):
    where=O/(label+'-make');target=where/('src/'+OWNER+'.c.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr
    commands=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')];assert len(commands)in(3,5),commands
    commands=[[str(target_packet.TOOLROOT/a[9:])if a.startswith('../tools/')else a for a in cmd]for cmd in commands]
    raw=None;diagnostics='';ran=[]
    for args in commands[:1 if len(commands)==3 else 3]:
        args=[source.relative_to(C).as_posix()if a=='src/'+OWNER+'.c'else a for a in args]
        if '>'in args:
            assert args[-2]=='>'
            with(C/args[-1]).open('w')as f:q=subprocess.run(args[:-2],cwd=C,stdout=f,stderr=subprocess.PIPE,text=True)
        else:q=subprocess.run(args,cwd=C,capture_output=True,text=True)
        assert q.returncode==0,q.stderr;ran.append(args)
        if args[0].endswith('/cc'):raw=C/args[args.index('-o')+1];diagnostics=q.stdout+q.stderr
        else:assert not q.stderr,q.stderr
    assert raw
    norm=re.sub(r'(?m)^(cfe: (?:Warning|Error) \d+:).*?, line \d+:',r'\1 <source-line>:',diagnostics)
    (O/(label+'-diagnostics.txt')).write_text(diagnostics);(O/(label+'-normalized-diagnostics.txt')).write_text(norm)
    (O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=commands,executed_raw_stages=ran),indent=2)+'\n')
    return raw
def row(obj,before,label,source):
    d,refs=payload(obj,FN);symbols={n:int(n.rsplit('_',1)[1],16)for rr in refs.values()for _,n in rr};words=bound_blob(d,refs,symbols)
    truth=struct.unpack('>112I',(O/'original-function.bin').read_bytes())
    q=dict(label=label,words=len(words),frame=(-words[0])&65535,direct_words=sum(x==y for x,y in zip(words,truth)),raw_neighbors=same_functions(before,obj,(FN,)),pools_unchanged=normalized_pools(before)==normalized_pools(obj),diagnostics_unchanged=(O/'before-normalized-diagnostics.txt').read_text()==(O/(label+'-normalized-diagnostics.txt')).read_text(),source_sha256=sha(source),owner_sha256=sha(obj),source_installed=target_packet.installed(),matching_credit=0)
    assert q['raw_neighbors']==7 and q['pools_unchanged'];return q
import struct
