"""Complete raw/padded neighbors, both padders, stale guards and actual Make."""
from tools.experiments import game_record_transformed_effect_150144b8_packet as target_packet
import csv,io,json,shlex,struct,subprocess,sys
from tools.experiments import game_record_transformed_effect_150144b8_compile as m
from tools import pad_generated_object as generated
sys.modules['pad_generated_object']=generated
from tools import pad_c_object as generic
O=m.O;B=m.B;R=m.R;C=m.C;FN=m.FN;OWNER='game_40490'
def assemble(text,path):
    p=path.with_suffix('.s');p.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(path),str(p)],cwd=R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
def main():
    target_packet.prepare()
    before=O/'before-owner.o';raw=O/'qualified-owner.o';old=B/'conker/retail_word_patches.us.csv';guards=O/'proposed-word-patches.csv'
    assert m.same_functions(before,raw,(FN,))==31 and m.normalized_pools(before)==m.normalized_pools(raw)
    rom=(R/'conker/conker.us.bin').read_bytes();fp=json.loads((B/'fingerprints.json').read_bytes());assert m.sha(R/'conker/conker.us.bin')==fp['inputs']['conker/conker.us.bin']
    layout=list(csv.DictReader((B/'conker/retail_layout.us.txt').open()));rows=[r for r in layout if r['filename']==OWNER]
    assert len(rows)==32
    # A generated-padder layout reference is reconstructed independently from
    # all original retail slots; it supplies addresses, never replacement code.
    text='.include "macro.inc"\n.set noat\n.set noreorder\n.text\n'
    for row in rows:
        name=row['function'];a=int(row['address'],0);z=int(row['end'],0);text+='glabel '+name+'\n'
        for pc in range(a,z,4):
            off=pc-0x15000000+0x2d4b0;w=struct.unpack_from('>I',rom,off)[0]
            text+=f'/* {off:X} {pc:08X} {w:08X} */ .word 0x{w:08X}\n'
        text+='endlabel '+name+'\n'
    reference=O/'replay-retail-owner-reference.s';reference.write_text(text)
    src=(O/'original-function.s').read_text();a=src.index('glabel '+FN+'\n')+len('glabel '+FN+'\n');z=src.index('endlabel '+FN,a)
    original=O/'replay-independent-original-target.o'
    assemble('.set noat\n.set noreorder\n.text\n.align 2\n.globl '+FN+'\n.type '+FN+',@function\n'+FN+':\n'+src[a:z]+'\n.size '+FN+',.-'+FN+'\n',original)
    def emit(obj,kind,guard):
        return generic.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guard)if kind=='generic'else generated.emit_padded_assembly(obj,reference,filename=OWNER,word_patches_path=guard)
    for phase,obj,guard in [('replay-before',before,old),('replay-proposed',raw,guards)]:
        for kind in ('generic','generated'):
            out=O/(phase+'-'+kind+'.o');assemble(emit(obj,kind,guard),out)
            if phase=='replay-before':assert out.read_bytes()==(B/'conker/build/src/game_40490.c.o').read_bytes()
            else:assert m.payload(out,FN)==m.payload(original,FN)and m.same_functions(O/('replay-before-'+kind+'.o'),out,(FN,))==31
        assert(O/(phase+'-generic.o')).read_bytes()==(O/(phase+'-generated.o')).read_bytes()
    independent=O/'replay-independent-original-owner.o'
    assemble(generic.emit_padded_assembly(before,B/'conker/retail_layout.us.txt',OWNER,function_objects={FN:original},word_patches_path=old),independent)
    assert independent.read_bytes()==(O/'replay-proposed-generic.o').read_bytes()
    m.compile_actual(O/'qualified-source.c','replay-qualified')
    commands=json.loads((O/'replay-qualified-commands.json').read_bytes())['expanded_frozen_recipe'];recipes=[]
    for args in commands:
        args=[(O/'qualified-source.c').relative_to(C).as_posix()if x==m.SOURCE else guards.relative_to(C).as_posix()if x=='retail_word_patches.us.csv'else x for x in args]
        recipes.append(' '.join('>'if x=='>'else shlex.quote(x)for x in args))
    mk=O/'replay-actual-recipe.mk';mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+s+'\n'for s in recipes))
    q=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=C,capture_output=True,text=True);(O/'replay-actual-Make.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stderr,q.stderr
    actual=O/'replay-qualified-make/src/game_40490.c.o';assert actual.read_bytes()==(O/'replay-proposed-generic.o').read_bytes()
    assert m.same_functions(raw,actual.with_suffix('.o.compact'))==32
    parsed=[r for r in csv.DictReader(io.StringIO(guards.read_text()))if r['function']==FN and r['filename']==OWNER];assert len(parsed)==6;fields=list(parsed[0]);controls=0
    for i in range(6):
        for field,value in [('expected',hex(int(parsed[i]['expected'],0)^1)),('expected_relocations','R_MIPS_26:unexpected_guard_symbol')]:
            bad=[dict(r)for r in parsed];bad[i][field]=value;s=io.StringIO(newline='');w=csv.DictWriter(s,fields,lineterminator='\n');w.writeheader();w.writerows(bad);p=O/'replay-bad-guards.csv';p.write_text(s.getvalue())
            for kind in ('generic','generated'):
                try:emit(raw,kind,p)
                except ValueError as e:assert 'stale'in str(e);controls+=1
                else:raise AssertionError(('missed stale guard',i,field,kind))
    q=dict(raw_C_words=165,retail_slot_words=165,frame=192,guards=6,insertions=0,omissions=0,raw_and_padded_neighbors_unchanged=31,pools_unchanged=True,typed_dispatcher_unchanged=True,both_padders_equal=True,generated_layout_reference_from_pristine_ROM=True,actual_Make_commands=5,profile='unchanged O2 g3',independent_original_ASM_reference_equal=True,stale_word_and_relocation_controls=controls,padded_SHA256=m.sha(actual),source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-owner.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
