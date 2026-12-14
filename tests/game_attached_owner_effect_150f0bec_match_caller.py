"""Qualify the actual caller's explicit void prototype through its full five-stage owner."""
from tools.tests.game_attached_owner_effect_150f0bec_match_qualify import *
import shlex
CALLER_SOURCE='src/game_981E0.c';CALLER='func_15071764';CALLER_ENTRY=0x15071764
def compile_owner(path,label):
    folder=O/(label+'-make');target=folder/(CALLER_SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    x=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+folder.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);(O/(label+'-Make-dry.log')).write_text(x.stdout+x.stderr);assert x.returncode==0,x.stderr
    rows=[shlex.split(s)for s in x.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')];assert len(rows)==5 and sum('asm_processor.py'in v for row in rows for v in row)==2
    commands=[];captures={};substitution={CALLER_SOURCE:path.relative_to(C).as_posix(),'retail_word_patches.us.csv':OLD_GUARDS.relative_to(C).as_posix(),'retail_layout.us.txt':(B/'conker/retail_layout.us.txt').relative_to(C).as_posix()}
    for i,row in enumerate(rows):
        cmd=[substitution.get(v,v)for v in row]
        if '>'in cmd:
            at=cmd.index('>');out=C/cmd[at+1];assert len(cmd)==at+2;out.parent.mkdir(parents=True,exist_ok=True);x=subprocess.run(cmd[:at],cwd=C,capture_output=True,text=True);out.write_text(x.stdout);log=x.stderr
        else:x=subprocess.run(cmd,cwd=C,capture_output=True,text=True);log=x.stdout+x.stderr
        (O/(label+'-stage%d.log'%i)).write_text(log);assert x.returncode==0,(label,i,log[-3000:]);commands.append(cmd)
        if i in(1,2,4):
            p=C/(row[row.index('-o')+1]if i in(1,4)else row[row.index('--post-process')+1]);key={1:'raw',2:'postprocessed',4:'padded'}[i];dst=O/(label+'-'+key+'.o');assert not dst.exists();dst.write_bytes(p.read_bytes());captures[key]=dst
    (O/(label+'-commands.json')).write_text(json.dumps(commands,indent=2)+'\n');return captures
def main():
    dest=O/'caller-v15.json';assert not dest.exists();old=(B/'conker'/CALLER_SOURCE).read_text();needle='void func_15071764(s32 arg0) {';assert old.count(needle)==1
    source=old.replace(needle,'void func_150F0BEC(struct127 *);\n\n'+needle);proposed=O/'proposed-game_981E0.c';assert not proposed.exists();proposed.write_text(source)
    before=compile_owner(B/'conker'/CALLER_SOURCE,'caller-baseline-v15');after=compile_owner(proposed,'caller-proposed-v15')
    for key in('raw','postprocessed'):
        assert same_functions(before[key],after[key])==len(parse_object(before[key])[1])and normalized_pools(before[key])==normalized_pools(after[key]),key
    original_owner=B/'conker/build/src/game_981E0.c.o';assert before['padded'].read_bytes()==after['padded'].read_bytes()==original_owner.read_bytes()
    raw=(R/'conker/conker.us.bin').read_bytes()[0x9ec14:0x9ec14+124];assert len(raw)==124 and tuple(bound_blob(*payload(original_owner,CALLER),SYMBOLS))==struct.unpack('>31I',raw)
    (O/'original-caller-v15.bin').write_bytes(raw);fn=json.loads((O/'preparation-v3.json').read_bytes());assert fn['census']==dict(JAL=['0x9ec30'],tail_J=[],pointer_literal=[])
    row=dict(passed=True,actual_caller=CALLER,caller_words=31,caller_original_ROM='0x9ec14',JAL='0x15071780',void_result_ignored_and_struct127_factory_owner=True,explicit_void_prototype_only_caller_source_change=True,fresh_caller_IDOs=2,actual_stages_per_compile=5,all_raw_postprocessed_and_padded_functions_and_pools_fixed=True,whole_padded_caller_owner_identical=True,caller_owner_functions=len(parse_object(before['padded'])[1]),source_SHA256=sha(proposed),padded_SHA256=sha(after['padded']),full_connected_caller_execution_pending=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
