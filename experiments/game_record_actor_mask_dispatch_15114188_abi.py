"""Original zero-argument caller, live indirect words and local prototype repair."""
import hashlib,json,re,shlex,struct,subprocess
from tools.experiments import game_record_actor_mask_dispatch_15114188_compile as r
from tools import pad_c_object as pc
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_record_actor_mask_dispatch_15114188_owner import assemble
def main():
 rom=(r.R/'conker/conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==json.loads((r.B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
 text=(r.B/'conker/asm/nonmatchings/game_45B80/func_15019130.s').read_text();rows=[tuple(int(x,16)for x in q)for q in re.findall(r'/\*\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]{8})\s+\*/',text)]
 blob=struct.pack('>%dI'%len(rows),*[w for _,_,w in rows]);assert blob==rom[rows[0][0]:rows[0][0]+len(blob)]
 elf=(r.B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,rows[0][1],len(blob));production_equal=elf[at:at+len(blob)]==blob
 i=next(i for i,(off,_,_)in enumerate(rows)if off==0x46660);assert [w for _,_,w in rows[i:i+4]]==[0x0d445062,0,0x0d41128a,0]
 assert json.loads((r.O/'anchor.json').read_bytes())['prepared_image_JAL_offsets']==['0x46660']
 source=(r.B/'conker/src/game_45B80.c').read_text();needle='s32 func_15114188(void);';assert source.count(needle)==1;proposed=source.replace(needle,'void func_15114188(void);');p=r.O/'proposed-caller.c';p.write_text(proposed)
 build=r.O/'caller-make';target=build/'src/game_45B80.c.o';target.parent.mkdir(parents=True,exist_ok=True)
 q=subprocess.run(['make','-f',str(r.B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+build.relative_to(r.C).as_posix(),target.relative_to(r.C).as_posix()],cwd=r.C,capture_output=True,text=True);assert q.returncode==0,q.stderr
 recipe=[shlex.split(line)for line in q.stdout.replace('\\\n','').splitlines()if line and not line.startswith('rm ')];assert len(recipe)==3 and recipe[1][1]=='../tools/pad_c_object.py',recipe
 toolroot=getattr(r,'TOOLROOT',r.R/'tools');toolprefix=__import__('os').path.relpath(toolroot,r.C).replace('\\','/')
 recipe=[[p.relative_to(r.C).as_posix()if x=='src/game_45B80.c'else(r.O/'proposed-guards.csv').relative_to(r.C).as_posix()if x=='retail_word_patches.us.csv'else toolprefix+x[len('../tools'):]if x.startswith('../tools/')else x for x in row]for row in recipe]
 mk=r.O/'caller-actual.mk';mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(x if x=='>'else shlex.quote(x)for x in row)+'\n'for row in recipe))
 q=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=r.C,capture_output=True,text=True);(r.O/'caller-Make.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
 before=r.B/'conker/build/src/game_45B80.c.o';assert before.read_bytes()==target.read_bytes();(r.O/'proposed-caller-padded.o').write_bytes(target.read_bytes())
 (r.O/'caller-proposals.json').write_text(json.dumps({'conker/src/game_45B80.c':'proposed-caller.c'},indent=2)+'\n')
 q=dict(function=r.FN,signature='void (void)',original_caller='func_15019130',caller_words=len(rows),caller_prepared_offset=hex(rows[0][0]),caller_SHA256=hashlib.sha256(blob).hexdigest(),caller_current_complete_body_equals_original=production_equal,original_call='0x150191B0',call_window_words=4,result_ignored_before_next_unconditional_call=True,indirect_argument_words=['record','actor','live record base','function address in A3'],native_callback_signature='void (u8 *, u8 *, u8 *)',direct_helper_signature='void (u8 *, s32)',caller_actual_Make_stages=len(recipe),caller_prototype_repaired=True,complete_caller_object_every_byte_unchanged=True,unchanged_caller_functions=r.same_functions(before,target),source_installed=False,matching_credit=0)
 (r.O/'abi-audit.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
