"""Fold eight representation spills and close the retained retail schedule."""
from tools.experiments.game_swimming_proximity_150b10f0_match import *
import csv,io
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import assembly,restore_labels
OWNER='generated_DE5A0'

def assemble(text,label):
    source,obj=O/(label+'.s'),O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=R,capture_output=True,text=True)
    (O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj

def main():
    assert not(O/'selection-v14.json').exists()
    selected=O/'selected-source-v14.c';assert not selected.exists()
    text=(O/'candidate-v11-alias.c').read_text().replace('/* Non-matching placeholders for the text-only asm slice asm/DE5A0.s. */','/* Recovered routines and remaining placeholders for asm/DE5A0.s. */')
    text=text.replace('    union { f32 value; u32 bits; } savedX, savedZ;','    /* Preserve float representations in the SDK\'s integer snapshot fields. */\n    union { f32 value; u32 bits; } savedX, savedZ;')
    selected.write_text(text.rstrip()+'\n')
    raw=evaluate(selected,'selected-v14');assert same_functions(O/'baseline-v10-owner.o',raw,(FN,))==4
    assert normalized_pools(raw)==normalized_pools(O/'baseline-v10-owner.o')
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v14')
    truth,rr=payload(original,FN);blob,refs=payload(raw,FN);assert len(truth)==524 and len(blob)==556
    assert tuple(bound_blob(truth,rr,SYMBOLS))==struct.unpack('>131I',(O/'original-target.bin').read_bytes())
    omitted={10,13,14,17,69,71,73,74}
    expected_omitted={10:0xe7a40054,13:0x8fae0054,14:0xe7a60050,17:0x8faf0050,69:0xafac0054,71:0xc7a80054,73:0xafad0050,74:0xc7a60050}
    assert {i:int.from_bytes(blob[4*i:4*i+4],'big')for i in omitted}==expected_omitted
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())));out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\n')
    spec=lambda values:';'.join(k+':'+n for k,n in values)or'-'
    rows=[];direct=0;at=0;mapping=[]
    for i in range(139):
        offset=i*4;before=int.from_bytes(blob[offset:offset+4],'big');oldr=refs.get(offset,[]);omit=i in omitted
        after=before if omit else int.from_bytes(truth[at:at+4],'big');newr=oldr if omit else rr.get(at,[])
        equal=not omit and before==after and oldr==newr;direct+=equal
        mapping.append(dict(raw=i,retail=None if omit else at//4,omitted=omit))
        if not equal:
            row=dict(filename=OWNER,function=FN,offset=hex(offset),expected=hex(before),replacement=hex(after),expected_relocations=spec(oldr),replacement_relocations=spec(newr),note='Fold defined float-bit representation spills and normalize closed register stack and instruction scheduling',insert_after='',insert_after_relocations='',omit='true'if omit else'false');writer.writerow(row);rows.append(row)
        if not omit:at+=4
    assert at==524 and direct>60 and len(rows)<79,(direct,len(rows))
    suffix=out.getvalue().encode();guards=O/'selected-guards-v14.csv';assert not guards.exists();guards.write_bytes(head+suffix);(O/'guard-suffix-v14.csv').write_bytes(suffix);(O/'guard-mapping-v14.json').write_text(json.dumps(mapping,indent=2)+'\n')
    assemble(assembly(truth,rr,FN),'normalized-v14');routes={}
    for kind in('generated','generic'):
        def emit(obj,ledger):
            opts=dict(filename=OWNER,word_patches_path=ledger)
            return pg.emit_padded_assembly(obj,B/'conker/asm/DE5A0.s',**opts)if kind=='generated'else restore_labels(pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',**opts),B/'conker/asm/DE5A0.s')
        old=assemble(emit(O/'baseline-v10-owner.o',B/'conker/retail_word_patches.us.csv'),'baseline-v14-'+kind);assert old.read_bytes()==(B/'conker/build/src/game/generated_DE5A0.c.o').read_bytes()
        obj=assemble(emit(raw,guards),'selected-v14-'+kind);assert payload(obj,FN)==payload(original,FN)
        assert same_functions(old,obj,(FN,))==4 and normalized_pools(obj)==normalized_pools(old)
        routes[kind]=dict(object=obj.name,sha256=sha(obj))
    assert routes['generated']['sha256']==routes['generic']['sha256']
    report=dict(passed=True,source_SHA256=sha(selected),raw_SHA256=sha(raw),raw_words=139,retail_words=131,frame=88,direct_retained_words=direct,word_replacements=len(rows)-8,guard_rows=len(rows),insertions=0,omissions=8,omitted_raw_word_indexes=sorted(omitted),representation_spills_at_stack_offsets=[80,84],all_four_other_raw_and_padded_functions_fixed=True,entire_raw_and_padded_pools_fixed=True,profile_unchanged=True,old_guard_ledger_identical_byte_prefix=True,routes=routes,behavioral_qualification_still_required=True,source_installed=False,matching_credit=0)
    (O/'selection-v14.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
