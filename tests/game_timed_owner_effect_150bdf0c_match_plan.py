"""Classify every private emitter delta; no source/ledger installation."""
from tools.experiments.game_timed_owner_effect_150bdf0c_match import *
import re

def main():
    dest=O/'plan-v8.json';assert not dest.exists()
    source=O/'original-v8.s';obj=O/'original-v8.o';assert not source.exists()and not obj.exists()
    source.write_text('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n')
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    truth,tr=payload(obj,FN);raw,refs=payload(O/'candidate-v5-owner.o',FN)
    a,b=struct.unpack('>142I',raw),struct.unpack('>145I',truth)
    assert tuple(bound_blob(truth,tr,SYMBOLS))==struct.unpack('>145I',(O/'original-target.bin').read_bytes())
    assert len(raw)==568 and len(truth)==580
    insertions={94:(95,0x26030028),105:(107,0xafa30034),133:(136,0x8fa80034)}
    for i,(j,w)in insertions.items():assert b[j]==w
    mapping={i:i+(i>=95)+(i>=106)+(i>=134)for i in range(142)}
    covered=set(mapping.values())|{j for j,w in insertions.values()};assert covered==set(range(145))
    changes=[];unchanged=0
    for i,w in enumerate(a):
        j=mapping[i];v=b[j]
        assert refs.get(4*i,[])==tr.get(4*j,[]),(i,j,'Binding changed')
        if w==v:unchanged+=1;continue
        op,rs,rt=w>>26,w>>21&31,w>>16&31
        if i in(0,139):
            assert w>>16==v>>16==0x27bd and(abs(((v&65535)^32768)-32768)-abs(((w&65535)^32768)-32768))==8
            kind='frame-eight-bytes'
        elif i==10:
            assert w>>16==v>>16 and(v&65535)-(w&65535)==3;kind='branch-crosses-three-materialization-words'
        elif i in(95,103):
            assert op==v>>26==35 and rs==16 and v>>21&31==3 and rt==v>>16&31 and w&65535==40 and v&65535==0
            kind='same-owner-address-through-materialized-context'
        elif i==136:
            assert w==0xa619002c and v==0xa5190004;kind='same-timer-address-through-reloaded-context'
        else:
            assert op in(9,40,41,43,49,57)and rs==29 and w>>16==v>>16 and(v&65535)-(w&65535)==4,(i,j,hex(w),hex(v))
            kind='config88-moves-entry-minus88-to-minus92'
        changes.append(dict(raw_index=i,retail_index=j,raw=f'{w:08X}',retail=f'{v:08X}',classification=kind))
    report=dict(passed=True,raw_words=142,retail_words=145,raw_frame=232,retail_frame=240,
                unchanged_mapped_words=unchanged,changed_mapped_words=len(changes),changes=changes,
                inserted_owner_context_words=[dict(after_raw=i,retail_index=j,word=f'{w:08X}')for i,(j,w)in insertions.items()],
                all_raw_words_and_all_retail_words_accounted=True,all_named_relocations_unchanged_under_index_map=True,
                config88_raw_entry_relative=-88,config88_retail_entry_relative=-92,
                payload88_raw_entry_relative=-176,payload88_retail_entry_relative=-184,
                semantic_context_materialization_and_private_byte_mapping_proof_still_required=True,
                existing_secondary_interpolation_profile_and7_neighbors_unchanged=True,
                source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='changes'}),flush=True)

if __name__=='__main__':main()
