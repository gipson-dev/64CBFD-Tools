"""Qualify the caller-local void prototype and its complete normal-C owner."""
import hashlib,json,shlex,struct,subprocess
from pathlib import Path
from tools.experiments import game_record_resource_activation_15113c88_compile as r
from tools.experiments import game_record_resource_activation_15113c88_packet as target_packet
from tools.pad_generated_object import parse_object
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SOURCE='src/game_45B80.c'
def compile_owner(label,source):
 label="replay-"+label
 p=r.O/(label+'-source.c');p.write_bytes(source);target=r.O/(label+'-make')/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
 q=subprocess.run(['make','-f',str(r.B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+(r.O/(label+'-make')).relative_to(r.C).as_posix(),target.relative_to(r.C).as_posix()],cwd=r.C,capture_output=True,text=True);assert q.returncode==0,q.stderr
 recipe=[shlex.split(line)for line in q.stdout.replace('\\\n','').splitlines()if line and not line.startswith('rm ')];assert len(recipe)==3 and recipe[0][0]=='../ido/ido5.3_recomp/cc'and recipe[1][1]=='../tools/pad_c_object.py'and recipe[2][0]=='mips-linux-gnu-as'
 assert all(x in recipe[0]for x in('-O2','-g3','-mips2','-o32'))
 recipe=[[p.relative_to(r.C).as_posix()if x==SOURCE else x for x in row]for row in recipe]
 recipe=[[str(r.TOOLROOT/x[9:])if x.startswith('../tools/')else x for x in row]for row in recipe]
 mk=r.O/(label+'-actual.mk');mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(shlex.quote(x)for x in row)+'\n'for row in recipe))
 q=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=r.C,capture_output=True,text=True);(r.O/(label+'-Make.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
 raw=r.O/(label+'-owner.o');raw.write_bytes(Path(str(target)+'.compact').read_bytes());out=r.O/(label+'-padded-owner.o');out.write_bytes(target.read_bytes());(r.O/(label+'-commands.json')).write_text(json.dumps(recipe,indent=2)+'\n');return raw,out
def main():
 target_packet.prepare()
 old=(r.B/'conker/src/game_45B80.c').read_bytes();new=(r.O/'proposed-caller.c').read_bytes();assert new==old.replace(b's32 func_15113C88(void);',b'void func_15113C88(void);')
 before,bp=compile_owner('caller-baseline',old);after,ap=compile_owner('caller-selected',new)
 assert bp.read_bytes()==ap.read_bytes()==(r.B/'conker/build/src/game_45B80.c.o').read_bytes()
 count=r.same_functions(before,after,());assert count==len(parse_object(before)[1])
 assert r.normalized_pools(before)==r.normalized_pools(after)
 for fn in parse_object(before)[1]:assert r.payload(before,fn)==r.payload(after,fn)
 q=dict(caller_source='conker/src/game_45B80.c',only_source_change='s32 func_15113C88(void) -> void func_15113C88(void)',actual_recipe_stages=3,stock_O2_g3_mips2_o32=True,all_raw_function_bodies_and_bindings_unchanged=count,literal_pools_unchanged=True,complete_padded_owner_every_byte_equal_before_after_and_production=True,source_before_SHA256=sha(r.B/'conker/src/game_45B80.c'),source_after_SHA256=sha(r.O/'proposed-caller.c'),raw_before_SHA256=sha(before),raw_after_SHA256=sha(after),padded_SHA256=sha(ap),linked_image_change_from_caller=0,private_debug_type_and_source_provenance_not_claimed_identical=True,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-caller-owner-screen.json').write_text(json.dumps(q,indent=2)+'\n');stable={k:v for k,v in q.items()if k not in('raw_before_SHA256','raw_after_SHA256')};print(json.dumps(stable),flush=True);return stable
