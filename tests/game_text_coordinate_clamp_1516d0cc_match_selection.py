"""Close the rectangle schedule and preserve both unreachable retail return words."""
from tools.experiments.game_text_coordinate_clamp_1516d0cc_match import *
from tools.experiments.game_text_coordinate_clamp_1516d0cc_match import assemble
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import assembly,restore_labels
import csv,io
OWNER='generated_197C20'
def main():
    assert not(O/'selection-v16.json').exists()
    raw=O/'canonical-v32-owner.o';original=O/'original-v15.o';blob,refs=payload(raw,FN);truth,rr=payload(original,FN)
    assert len(blob)==512 and len(truth)==532
    inserts={28:0x00000000,67:0xc7a4002c,78:0xc4b00000,126:0,127:0}
    assert int.from_bytes(blob[126*4:127*4],'big')==0x03e00008 and int.from_bytes(blob[127*4:128*4],'big')==0
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())));out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\n')
    spec=lambda values:';'.join(k+':'+n for k,n in values)or'-'
    rows=[];direct=0;at=0;mapping=[]
    for i in range(128):
        offset=i*4;before=int.from_bytes(blob[offset:offset+4],'big');oldr=refs.get(offset,[])
        after=int.from_bytes(truth[at:at+4],'big');newr=rr.get(at,[]);insert=inserts.get(i)
        equal=before==after and oldr==newr;direct+=equal;mapping.append(dict(raw=i,retail=at//4,insert_after=insert))
        if insert is not None:assert int.from_bytes(truth[at+4:at+8],'big')==insert and not rr.get(at+4),(i,at,insert)
        if not equal or insert is not None:
            row=dict(filename=OWNER,function=FN,offset=hex(offset),expected=hex(before),replacement=hex(after),expected_relocations=spec(oldr),replacement_relocations=spec(newr),note='Normalize closed rectangle FPR allocation and edge materialization schedule; retain retail pipeline delay and unreachable return tail',insert_after=hex(insert)if insert is not None else'',insert_after_relocations='-'if insert is not None else'',omit='false');writer.writerow(row);rows.append(row)
        at+=4+4*(insert is not None)
    assert at==532 and direct>40 and len(rows)<92,(at,direct,len(rows))
    suffix=out.getvalue().encode();guards=O/'selected-guards-v16.csv';assert not guards.exists();guards.write_bytes(head+suffix);(O/'guard-suffix-v16.csv').write_bytes(suffix);(O/'guard-mapping-v16.json').write_text(json.dumps(mapping,indent=2)+'\n')
    assert same_functions(O/'baseline-v6-owner.o',raw,(FN,))==11 and normalized_pools(raw)==normalized_pools(O/'baseline-v6-owner.o')
    assemble(assembly(truth,rr,FN),'normalized-v16');routes={}
    for kind in('generated','generic'):
        def emit(obj,ledger):
            opts=dict(filename=OWNER,word_patches_path=ledger)
            return pg.emit_padded_assembly(obj,B/'conker/asm/197C20.s',**opts)if kind=='generated'else restore_labels(pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',**opts),B/'conker/asm/197C20.s')
        old=assemble(emit(O/'baseline-v6-owner.o',B/'conker/retail_word_patches.us.csv'),'baseline-v16-'+kind);assert old.read_bytes()==(B/'conker/build/src/game/generated_197C20.c.o').read_bytes()
        obj=assemble(emit(raw,guards),'selected-v16-'+kind);assert payload(obj,FN)==payload(original,FN)
        assert same_functions(old,obj,(FN,))==11 and normalized_pools(obj)==normalized_pools(old)
        routes[kind]=dict(object=obj.name,sha256=sha(obj))
    assert routes['generated']['sha256']==routes['generic']['sha256']
    report=dict(passed=True,source_SHA256=sha(O/'selected-source-v32.c'),raw_SHA256=sha(raw),raw_words=128,retail_words=133,frame=48,direct_retained_words=direct,word_replacements=sum(mapping[i]['raw']>=0 and int.from_bytes(blob[i*4:i*4+4],'big')!=int.from_bytes(truth[mapping[i]['retail']*4:mapping[i]['retail']*4+4],'big')or refs.get(i*4,[])!=rr.get(mapping[i]['retail']*4,[])for i in range(128)),guard_rows=len(rows),insertions=5,omissions=0,inserted_raw_anchors=inserts,insertions_explained=['one pipeline NOP','retail top-edge reload','retail X reload after Y store','NOP restoring first return delay','NOP after retained unreachable second JR'],all_11_other_raw_and_padded_functions_fixed=True,entire_raw_and_padded_pools_fixed=True,profile_unchanged=True,old_guard_ledger_identical_byte_prefix=True,routes=routes,behavioral_qualification_still_required=True,source_installed=False,matching_credit=0)
    (O/'selection-v16.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
