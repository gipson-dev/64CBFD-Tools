from tools.experiments import game_record_actor_spawn_150130b4_packet as target_packet
"""Complete owner, both padders, new table binding, actual Make and stale guards."""
import csv,io,json,shlex,struct,subprocess
from tools.experiments import game_record_actor_spawn_150130b4_compile as m
from tools import pad_generated_object as generated
import sys
sys.modules['pad_generated_object']=generated
from tools import pad_c_object as generic
O=m.O;B=m.B;R=m.R;C=m.C;FN=m.FN;OWNER='game_40490';JT='jtbl_800965E4_game'

def assemble(text,path):
    p=path.with_suffix('.s');p.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(path),str(p)],cwd=R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr

def main():
    target_packet.prepare()
    before=O/'before-owner.o';raw=O/'qualified-owner.o';old=B/'conker/retail_word_patches.us.csv';guards=O/'proposed-word-patches.csv'
    assert m.same_functions(before,raw,(FN,))==31
    assert m.normalized_pools(before)=={'.rodata':None,'.data':None}
    pools=m.normalized_pools(raw);assert pools['.data']is None
    data,refs=pools['.rodata'];assert len(data)==80 and len(refs)==19 and data[76:]==bytes(4)
    original_table=json.loads((O/'caller-audit.json').read_bytes())['bindings'][JT]['words']
    assert all(name==FN and value+4==int(original_table[i],16)-0x150130b4 and off==i*4 for i,(off,name,value)in enumerate(refs))
    rom=(R/'conker/conker.us.bin').read_bytes();fp=json.loads((B/'fingerprints.json').read_bytes());assert m.sha(R/'conker/conker.us.bin')==fp['inputs']['conker/conker.us.bin']
    rows=[r for r in csv.DictReader((B/'conker/retail_layout.us.txt').open())if r['filename']==OWNER];assert len(rows)==32
    text='.include "macro.inc"\n.set noat\n.set noreorder\n.text\n'
    for row in rows:
        name=row['function'];text+='glabel '+name+'\n'
        for pc in range(int(row['address'],0),int(row['end'],0),4):
            off=pc-0x15000000+0x2d4b0;w=struct.unpack_from('>I',rom,off)[0];text+=f'/* {off:X} {pc:08X} {w:08X} */ .word 0x{w:08X}\n'
        text+='endlabel '+name+'\n'
    reference=O/'replay-retail-owner-reference.s';reference.write_text(text)
    original=O/'replay-independent-original-target.o';src=(O/'original-function.s').read_text();a=src.index('glabel '+FN+'\n')+len('glabel '+FN+'\n');z=src.index('endlabel '+FN,a)
    assemble('.set noat\n.set noreorder\n.text\n.align 2\n.globl '+FN+'\n.type '+FN+',@function\n'+FN+':\n'+src[a:z]+'\n.size '+FN+',.-'+FN+'\n',original)
    assert m.payload(original,FN)==m.payload(O/'normalization-original.o',FN)
    def emit(obj,kind,guard):
        return generic.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guard,rodata_symbol=JT)if kind=='generic'else generated.emit_padded_assembly(obj,reference,filename=OWNER,word_patches_path=guard,rodata_symbol=JT)
    for phase,obj,guard in [('replay-before',before,old),('replay-proposed',raw,guards)]:
        for kind in('generic','generated'):
            out=O/(phase+'-'+kind+'.o');assemble(emit(obj,kind,guard),out)
            if phase=='replay-before':assert out.read_bytes()==(B/'conker/build/src/game_40490.c.o').read_bytes()
            else:assert m.payload(out,FN)==m.payload(original,FN)and m.same_functions(O/('replay-before-'+kind+'.o'),out,(FN,))==31
        assert(O/(phase+'-generic.o')).read_bytes()==(O/(phase+'-generated.o')).read_bytes()
    independent=O/'replay-independent-original-owner.o';assemble(generic.emit_padded_assembly(before,B/'conker/retail_layout.us.txt',OWNER,function_objects={FN:original},word_patches_path=old,rodata_symbol=JT),independent)
    assert independent.read_bytes()==(O/'replay-proposed-generic.o').read_bytes()
    make=(B/'conker/Makefile').read_text();line='$(BUILD_DIR)/$(SRC_DIR)/game_40490.c.o: RETAIL_RODATA_SYMBOL := '+JT+'\n'
    assert line not in make;anchor='$(BUILD_DIR)/$(SRC_DIR)/game/generated_E4070.c.o: RETAIL_RODATA_SYMBOL := jtbl_8009FD00_game\n';assert make.count(anchor)==1
    proposed=O/'replay-proposed-Makefile';proposed.write_text(make.replace(anchor,line+anchor))
    where=O/'replay-qualified-make';target=where/'src/game_40490.c.o';target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(proposed),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr
    commands=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')];commands=[[str(target_packet.TOOLROOT/x[9:])if x.startswith('../tools/')else x for x in args]for args in commands];assert len(commands)==5
    assert '--rodata-symbol'in commands[3]and commands[3][commands[3].index('--rodata-symbol')+1]==JT
    assert '-O2'in commands[1]and '-g3'in commands[1]
    recipes=[];executed=[]
    for args in commands:
        args=[(O/'qualified-source.c').relative_to(C).as_posix()if x==m.SOURCE else guards.relative_to(C).as_posix()if x=='retail_word_patches.us.csv'else x for x in args];executed.append(args);recipes.append(' '.join('>'if x=='>'else shlex.quote(x)for x in args))
    mk=O/'replay-actual-recipe.mk';mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+s+'\n'for s in recipes))
    q=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=C,capture_output=True,text=True);(O/'replay-actual-Make.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stderr,q.stderr
    assert target.read_bytes()==(O/'replay-proposed-generic.o').read_bytes();assert m.same_functions(raw,target.with_suffix('.o.compact'))==32 and m.normalized_pools(raw)==m.normalized_pools(target.with_suffix('.o.compact'))
    (O/'replay-qualified-commands.json').write_text(json.dumps(dict(expanded_proposed_recipe=commands,executed_recipe=executed),indent=2)+'\n')
    parsed=[r for r in csv.DictReader(guards.open())if r['function']==FN and r['filename']==OWNER];assert len(parsed)==211;controls=0;fields=list(parsed[0])
    for i in range(len(parsed)):
        for field,value in [('expected',hex(int(parsed[i]['expected'],0)^1)),('expected_relocations','R_MIPS_26:unexpected_guard_symbol')]:
            bad=[dict(r)for r in parsed];bad[i][field]=value;s=io.StringIO(newline='');writer=csv.DictWriter(s,fields,lineterminator='\n');writer.writeheader();writer.writerows(bad);p=O/'replay-bad-guards.csv';p.write_text(s.getvalue())
            for kind in('generic','generated'):
                try:emit(raw,kind,p)
                except ValueError as e:assert 'stale'in str(e)and f'+0x{int(parsed[i]["offset"],0):X}'in str(e),str(e);controls+=1
                else:raise AssertionError(('missed stale guard',i,field,kind))
    q=dict(raw_C_words=405,retail_slot_words=406,alignment_words=0,frame=400,guards=211,insertions=1,omissions=0,raw_and_padded_neighbors_unchanged=31,compact_pool_addition_closed_to19_targets=True,all19_pool_targets_plus_inserted_NOP_equal_original=True,production_table_reused_without_data_changes=True,both_padders_equal=True,actual_Make_commands=5,actual_proposed_Makefile_rule_qualified=True,profile='unchanged O2 g3',independent_original_ASM_reference_equal=True,stale_word_and_relocation_controls=controls,padded_SHA256=m.sha(target),source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-owner.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
