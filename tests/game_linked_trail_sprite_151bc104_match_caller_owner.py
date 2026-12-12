"""Qualify the complete caller owner before and after the explicit declaration."""
from tools.experiments.game_linked_trail_sprite_151bc104_match import *
import os
CALLER_SOURCE='src/game/generated_97AA0.c'

def compile_caller(source,label):
    folder=O/(label+'-make');target=folder/(CALLER_SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','--no-print-directory','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+relative(folder),relative(target)],cwd=C,capture_output=True,text=True)
    (O/(label+'-Make-dry.log')).write_text(q.stdout+q.stderr);assert q.returncode==0
    rows=[shlex.split(line)for line in q.stdout.replace('\\\n','').splitlines()if line and not line.startswith('rm ')]
    assert len(rows)==5 and rows[1][0].endswith('/cc')and rows[3][1].endswith(('/pad_c_object.py','/pad_generated_object.py'))
    argslist=[]
    for i,row in enumerate(rows):
        args=[relative(source)if arg==CALLER_SOURCE else relative((B/'conker/retail_layout.us.txt'))if arg=='retail_layout.us.txt'else relative((B/'conker/retail_word_patches.us.csv'))if arg=='retail_word_patches.us.csv'else relative((B/'conker/asm/97AA0.s'))if arg=='asm/97AA0.s'else arg for arg in row]
        stdout=None
        if '>'in args:
            at=args.index('>');stdout=C/args[at+1];assert not stdout.exists();args=args[:at]
        q=subprocess.run(args,cwd=C,capture_output=True,text=True)
        (O/(label+'-stage%d.log'%i)).write_text(q.stderr if stdout else q.stdout+q.stderr);assert q.returncode==0,(q.stdout+q.stderr)[-4000:]
        if stdout:stdout.write_text(q.stdout)
        if i==2:
            raw=O/(label+'-raw.o');assert not raw.exists();raw.write_bytes(Path(str(target)+'.compact').read_bytes())
        argslist.append(args)
    (O/(label+'-commands.json')).write_text(json.dumps(argslist,indent=2)+'\n')
    return raw,target

def main():
    dest=O/'caller-owner-v21.json';assert not dest.exists()
    before=B/('conker/'+CALLER_SOURCE);text=before.read_text();needle='s32 func_1506A83C(s32 arg0, s32 arg1) {'
    assert text.count(needle)==1 and 'void func_151BC104(u8 *, u8, s32);'not in text
    selected=O/'selected-caller-v21.c';assert not selected.exists();selected.write_text(text.replace(needle,'void func_151BC104(u8 *, u8, s32);\n\nvoid func_1506A83C(s32 arg0, s32 arg1) {',1).replace('func_151BC104(arg0, 0xFF, 1);','func_151BC104((u8 *)(u32)arg0, 0xFF, 1);',1))
    assert 'void func_1506A83C(s32 arg0, s32 arg1)'in selected.read_text()and 'func_151BC104((u8 *)(u32)arg0, 0xFF, 1);'in selected.read_text()
    a,ap=compile_caller(before,'caller-before-v21');b,bp=compile_caller(selected,'caller-after-v21')
    count=same_functions(a,b);assert normalized_pools(a)==normalized_pools(b)
    old=B/('conker/build/'+CALLER_SOURCE+'.o');assert ap.read_bytes()==bp.read_bytes()==old.read_bytes()
    _,functions,_=parse_object(bp)
    row=dict(passed=True,explicit_constructor_declaration='void func_151BC104(u8 *, u8, s32);',complete_caller_owner_functions=len(functions),all_raw_functions_fixed=count,all_raw_pools_and_relocations_fixed=True,both_actual_five_stage_recipes_executed=True,both_whole_padded_owners_byte_identical_to_frozen_baseline=True,selected_source_SHA256=sha(selected),padded_SHA256=sha(bp),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
