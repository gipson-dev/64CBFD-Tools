"""Two isolated multiply-operand guards, both complete padders and stale controls."""
from pathlib import Path
import csv,io,json,shutil,struct,subprocess,sys
from tools.experiments import game_sequential_trail_emitter_151072bc_match as p
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
GUARDS=((74,0x46009102,0x46120102),(116,0x46002182,0x46040182))

def normalize(blob,refs):
    words=list(struct.unpack('>210I',blob))
    for index,expected,replacement in GUARDS:assert words[index]==expected;words[index]=replacement
    return struct.pack('>210I',*words),refs

def assemble(text,label):
    src,obj=p.O/(label+'.s'),p.O/(label+'.o');assert not src.exists() and not obj.exists();src.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=p.R,capture_output=True,text=True);(p.O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr);return obj

def emit(obj,kind,rules,**extra):
    args=dict(filename=p.OWNER,rodata_symbol='D_800A2420',word_patches_path=rules,**extra)
    if kind=='generic':return pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',**args)
    return pg.emit_padded_assembly(obj,p.B/'conker/asm/133190.s',**args)

def main():
    r=json.loads((p.O/'emitter-04-sequenced-report.json').read_bytes());assert r['raw_words']==r['retail_words']==210 and r['same_index_words']==208 and r['frame']==168
    source,selected=p.O/'selected-source.c',p.O/'selected-owner.o';assert not source.exists() and not selected.exists();shutil.copyfile(p.O/'emitter-04-sequenced-source.c',source);shutil.copyfile(p.R/r['raw_object'],selected);(p.O/'selected-report.json').write_text(json.dumps(r,indent=2)+'\n')
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text().replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN),'original-qualified')
    before=p.O/'before-owner.o';names=p.parse_object(before)[1];assert len(names)==37 and set(names)==set(p.parse_object(selected)[1]) and all(p.payload(before,n)==p.payload(selected,n) for n in names if n!=p.FN) and alloc_pools(before)==alloc_pools(selected)
    blob,refs=p.payload(selected,p.FN);truth,trefs=p.payload(original,p.FN);words=list(struct.unpack('>210I',blob));assert refs==trefs and len(refs)==14
    for index,expected,replacement in GUARDS:
        assert words[index]==expected and (expected&0xffe007ff)==(replacement&0xffe007ff) and ((expected>>11)&31)==((replacement>>16)&31) and ((expected>>16)&31)==((replacement>>11)&31)
        words[index]=replacement
    assert struct.pack('>210I',*words)==truth and struct.pack('>210I',*p.bound_blob(truth,trefs,p.SYMBOLS))==(p.O/'original-target.bin').read_bytes()
    old=(p.B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO(old.decode()));fields=reader.fieldnames;assert not any(row['function']==p.FN for row in reader)
    rows=[]
    for index,expected,replacement in GUARDS:
        row=dict.fromkeys(fields,'');row.update(filename=p.OWNER,function=p.FN,offset=hex(4*index),expected=f'0x{expected:08X}',replacement=f'0x{replacement:08X}',expected_relocations='-',replacement_relocations='-',note='Preserve retail commutative floating-multiply operand order in sequential trail radius',omit='false');rows.append(row)
    def ledger(label,items):
        stream=io.StringIO(newline='');csv.DictWriter(stream,fields,lineterminator='\n').writerows(items);out=p.O/label;assert not out.exists();out.write_bytes(old+stream.getvalue().encode());return out
    rules=ledger('selected-guards.csv',rows);(p.O/'new-guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n')
    for kind in('generic','generated'):
        a=assemble(emit(before,kind,p.B/'conker/retail_word_patches.us.csv'),'before-'+kind);b=assemble(emit(selected,kind,rules),'selected-'+kind);ref=assemble(emit(before,kind,p.B/'conker/retail_word_patches.us.csv',function_objects={p.FN:original}),'original-substitution-'+kind)
        assert b.read_bytes()==ref.read_bytes() and all(p.payload(a,n)==p.payload(b,n)for n in names if n!=p.FN)
        if kind=='generated':assert a.read_bytes()==(p.B/'conker/build/src/game/generated_133190.c.o').read_bytes()
    controls=[]
    for label,field,value in(('word','expected','0x00000000'),('relocation','expected_relocations','R_MIPS_26:func_150ADA20')):
        bad=[dict(row)for row in rows];bad[0][field]=value;bad_rules=ledger('negative-'+label+'.csv',bad)
        for kind in('generic','generated'):
            try:emit(selected,kind,bad_rules)
            except ValueError as ex:assert 'stale'in str(ex);controls.append([label,kind])
            else:raise AssertionError(('Ineffective guard control',label,kind))
    row=dict(function=p.FN,raw_words=210,retail_words=210,frame=168,raw_same_index_words=208,target_guards=2,only_two_commutative_multiply_operand_swaps=True,all_208_other_words_and_all_14_bindings_literal_equal=True,source_raw_NaN_payload_or_unmasked_FP_equivalence_claimed=False,insertions=0,omissions=0,whole_raw_and_padded_neighbors_fixed=36,GLOBAL_ASM_definitions_preserved=4,all_raw_allocatable_pools_and_register_metadata_fixed=True,rodata_binding_preserved='D_800A2420',both_complete_padders_equal_independent_original_substitution=True,effective_stale_controls=controls,source_sha256=p.sha(source),padded_owner_sha256=p.sha(p.O/'selected-generated.o'),guards_sha256=p.sha(rules),old_guard_prefix_bytes=len(old),source_installed=False,matching_credit=0)
    (p.O/'objects-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
