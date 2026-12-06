"""Actual guest overlaps and native type-compatible tree/flag aliases."""
from tools.tests.game_visibility_bitplane_150a6760_match_reference import *
from tools.tests import game_visibility_bitplane_150a6760_native as old
from tools.tests.test_game_projected_packet_draw import native_command
BASE_FIXTURE=g.fixture

def alias_cases(kinds=(3,4)):
    return list(itertools.product((0,1,7,14),(1,8,9,17),kinds,(0,1,5,7),range(2)))

def fixture(case):
    memory,args,meta=BASE_FIXTURE(case)
    if case[2]==3:
        g.put(memory,g.S['D_800BE5D8'],g.NODES)
        g.put(memory,g.NODES,0x55,2)
    else:
        assert case[2]==4
        g.put(memory,g.S['D_800BE5D0'],g.NODES)
        g.put(memory,g.CURSORS+meta['index']*4,0,2);meta['offset']=0
    return memory,args,meta

def main():
    programs={'original':struct.unpack('>62I',(O/'original-target.bin').read_bytes()),'raw':bound_blob(*payload(O/'selected-v8-owner.o',FN),g.S)}
    rows=alias_cases()
    for case in rows:
        memory,args,_=fixture(case);expected,_=reference(memory,args)
        for name,words in programs.items():assert g.public(g.machine(words,memory,args).memory)==g.public(expected),(name,case)
    # A tree leaf read through s16* can legally alias a node's s16 flags.
    # Stream/output byte overlap is guest-only here: the native host's byte
    # representation differs from the big-endian guest halfword layout.
    old.g.cases=lambda:alias_cases((3,));old.g.fixture=fixture;old.g.reference=reference
    source,old_body=old.program()
    whole=(O/'selected-source-v8.c').read_text();a=whole.index('void func_150A6760(');z=whole.index('/* The original loop export',a)
    body=whole[a:z].strip().replace('func_150A6760(','subject(')+'\n'
    assert source.count(old_body)==1;source=source.replace(old_body,body)
    old_line='D_800BE5D0=stream;D_800BE5D4=cursors+2;D_800BE5D8=(u8*)tree+32;D_800DBE48=c->count?output.nodes:NULL;'
    new_line='D_800BE5D0=stream;D_800BE5D4=cursors+2;D_800BE5D8=(u8*)&output.nodes[0].flags;D_800DBE48=c->count?output.nodes:NULL;'
    assert source.count(old_line)==1;source=source.replace(old_line,new_line)
    assert source.count('D_800BE5D8!=(u8*)tree+32')==1
    source=source.replace('D_800BE5D8!=(u8*)tree+32','D_800BE5D8!=(u8*)&output.nodes[0].flags')
    profiles={}
    def run(text,label,opt):
        path=O/(label+'.c');assert not path.exists();path.write_text(text);exe=path.with_suffix('')
        command=native_command(opt)+['-fstrict-aliasing',str(path),'-o',str(exe)]
        q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/(label+'-compile.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
        q=subprocess.run([str(exe)],capture_output=True,timeout=60)
        (O/(label+'-result.json')).write_text(json.dumps(dict(returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),command=command),indent=2)+'\n')
        return q
    for opt in('-O0','-O2','-O3'):
        q=run(source,'native-alias-v15-'+opt[1:],opt);assert(q.returncode,q.stdout,q.stderr)==(0,b'',b''),(opt,q.returncode,q.stderr[:1000])
        profiles[opt]=dict(cases=128,SDK32=True,strict_aliasing=True,UBSan=True)
    changed=body.replace('symbol = *(s16 *)cursor;','if (output == D_800DBE48) symbol = *(s16 *)cursor;')
    assert changed!=body
    q=run(source.replace(body,changed),'native-alias-v15-stale-leaf-control','-O2');assert(q.returncode,q.stdout,q.stderr)==(1,b'',b'')
    row=dict(passed=True,guest_cases=256,guest_executions=512,guest_overlap_kinds=['tree leaf is first output flags','bitstream bytes are first output flags'],native_type_compatible_tree_flag_alias_cases_per_profile=128,native_profiles=profiles,native_executions=390,stale_cached_leaf_control_rejected=True,native_stream_output_byte_alias_claimed=False,native_byte_alias_limitation='Native host byte order differs from the big-endian guest halfword representation.',source_installed=False,matching_credit=0)
    (O/'alias-qualification-v15.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
