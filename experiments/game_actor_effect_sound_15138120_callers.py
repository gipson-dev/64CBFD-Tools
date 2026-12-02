"""Qualify scoped void/width prototypes in both affected caller units."""
import json,subprocess
from tools.experiments import game_actor_effect_sound_15138120_compile as r
from tools import pad_generated_object as pg
from tools.experiments.game_actor_effect_sound_15138120_owner import assemble
def compile_owner(root,out,source,name):
 raw=out/(name+'.c');processed=out/(name+'-processed.c');obj=out/(name+'.o');raw.write_text(source)
 toolroot=getattr(r,'TOOLROOT',root/'tools');processor=['python3',str(toolroot/'asm-processor/asm_processor.py'),'-O2','-g3',raw.relative_to(r.C).as_posix()]
 q=subprocess.run(processor,cwd=r.C,capture_output=True,text=True);assert q.returncode==0 and not q.stderr,q.stderr;processed.write_text(q.stdout)
 template=json.loads((r.O/'selected-commands.json').read_bytes())[1];oldout=template.index('-o')+1;template[oldout]=obj.relative_to(r.C).as_posix();template[-1]=processed.relative_to(r.C).as_posix()
 q=subprocess.run(template,cwd=r.C,capture_output=True,text=True);diag=q.stdout+q.stderr;assert q.returncode==0,diag;(out/(name+'-diagnostics.txt')).write_text(diag)
 q=subprocess.run([*processor,'--post-process',obj.relative_to(r.C).as_posix(),'--assembler','mips-linux-gnu-as -EB -mtune=vr4300 -march=vr4300 -mabi=32 -I include','--asm-prelude','include/asm_processor_prelude.inc'],cwd=r.C,capture_output=True,text=True);assert q.returncode==0,q.stderr
 return obj,diag
def main():
 name='conker/src/game/translation_units/161520_actor_point_effects.c';old=(r.B/name).read_text();needle='s32 func_15138120(struct102 *, s32, u8);';assert old.count(needle)==1
 new=old.replace(needle,'void func_15138120(struct102 *, s32, u8);');(r.O/'proposed-effects.c').write_text(new)
 name2='conker/src/game/generated_1C1150.c';old=(r.B/name2).read_text();needle2='void func_15194B1C(u8 *arg0) {';assert old.count(needle2)==1
 new2=old.replace(needle2,'void func_15138120(struct102 *, s32, u8);\n\n'+needle2).replace('func_15138120(arg0, temp_v0, 0);','func_15138120((struct102 *)arg0, temp_v0, 0);');(r.O/'proposed-generated-caller.c').write_text(new2)
 raw,diag=compile_owner(r.R,r.O,new2,'proposed-generated-caller');assembly=pg.emit_padded_assembly(raw,r.B/'conker/asm/1C1150.s',filename='generated_1C1150',rodata_symbol='jtbl_800A8258_game',word_patches_path=r.O/'proposed-guards.csv')
 padded=assemble(assembly,'proposed-generated-caller-padded');before=r.B/'conker/build/src/game/generated_1C1150.c.o'
 assert padded.read_bytes()==before.read_bytes()
 (r.O/'caller-proposals.json').write_text(json.dumps({name:'proposed-effects.c',name2:'proposed-generated-caller.c'},indent=2)+'\n')
 q=dict(void_prototypes_consistent=True,typed_actor_cast_in_generated_caller=True,generated_caller_complete_padded_object_unchanged=True,all_generated_caller_functions_unchanged=r.same_functions(before,padded),scope='Two local declarations only, no shared header change; effects routine recompiled through actual owner recipe.',source_installed=False,matching_credit=0)
 (r.O/'caller-prototype-audit.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
