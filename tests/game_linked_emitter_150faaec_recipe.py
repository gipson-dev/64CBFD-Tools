"""Derive register/address/frame normalization from the complete compiled body.

The retail stream selects a scheduling permutation only after every instruction
is generated from a source instruction or one of two explicit field-address
materializations. No guards are installed or credited by this private screen.
"""
from pathlib import Path
from collections import defaultdict
import json,struct,subprocess,sys
from tools.experiments import game_linked_emitter_150faaec_match as p
R,O=p.R,p.O
def main():
    LABEL='selected';report=json.loads((p.O/(LABEL+'-report.json')).read_bytes());obj=p.R/report['raw_object'];blob,bindings=p.payload(obj,p.FN);raw=list(struct.unpack('>127I',blob));assert report['frame']==184
    source=p.O/'original-qualified.s';original_obj=p.O/'original-qualified.o'
    text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text().replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
    assert not source.exists()and not original_obj.exists();source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(original_obj),str(source)],cwd=p.R,capture_output=True,text=True);(p.O/'original-qualified-as.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    truth,truth_refs=p.payload(original_obj,p.FN);wanted=list(struct.unpack('>126I',truth));assert tuple(p.bound_blob(truth,truth_refs,p.SYMBOLS))==struct.unpack('>126I',(p.O/'original-target.bin').read_bytes())
    GMAP={16:17,17:16,19:18,20:19,21:20,22:21}
    def reg(word,shift):
        old=word>>shift&31;return (word&~(31<<shift))|(GMAP.get(old,old)<<shift)
    def signed(x):return ((x&65535)^32768)-32768
    def branch(w):return w>>26 in (4,5,6,7,20,21,22,23)or w>>26==1 or w>>26==17 and w>>21&31==8
    def token(w,refs):return (w&0xffff0000 if branch(w)else w,tuple(refs))
    atoms=[];omitted=[];transforms=[];root_lui=0;field_loads=[];commutations=0;accum_rewrites=0
    for i,w in enumerate(raw):
        op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63;off=w&65535;refs=list(bindings.get(4*i,[]));v=w;outrefs=refs[:];kind='source'
        if rs==29 and rt==18 and op in (35,43):
            assert off==0x68 and not refs;omitted.append(dict(source=i,word=hex(w),kind='unused-resource-base-save'if op==43 else'unused-resource-base-restore'));continue
        if op==9 and rs==rt==18:
            assert off==0 and refs==[('R_MIPS_LO16','D_80088B2C')];omitted.append(dict(source=i,word=hex(w),kind='fold-resource-base-addiu'));continue
        if op==15 and rt==18:
            assert off==0 and refs==[('R_MIPS_HI16','D_80088B2C')];v=(15<<26)|(14<<16);root_lui+=1;kind='move-resource-count-HI-to-use'
        elif rs==18 and op in (35,36):
            key={0:(36,14,'D_80088B2C'),4:(35,24,'D_80088B30'),8:(35,9,'D_80088B34')};assert off in key and (op,rt)==key[off][:2]and not refs
            symbol=key[off][2]
            if off:
                atoms.append(dict(source=None,insertion='field-HI-'+str(off),word=(15<<26)|(rt<<16),refs=[('R_MIPS_HI16',symbol)],kind='materialize-resource-field-HI'))
            v=(op<<26)|(rt<<21)|(rt<<16);outrefs=[('R_MIPS_LO16',symbol)];kind='fold-resource-field-offset-into-load';field_loads.append(off)
        else:
            if op==0 and fn!=13:
                for shift in (21,16,11):v=reg(v,shift)
            elif op in (9,12,13,15,35,36,43,5):
                v=reg(reg(v,21),16)
            elif op in (49,53,57,61):v=reg(v,21)
            elif op==17:
                if rs in (0,4):v=reg(v,16)
                else:assert rs in(8,16)
            elif op not in(0,3):raise AssertionError(('Unexpected instruction',i,hex(w)))
            if rs==29 and op in (35,43) and off>=0x30:
                assert rt in(16,17,19,20,21,22,31)
                new_offset=0x60 if rt==16 else off-8;v=(v&~65535)|new_offset
            elif rs==29 and op in (53,61):
                assert off in range(0x30,0x60,8);v=(v&~65535)|(off-8)
            elif op==9 and rs==29:
                if rt==29:assert signed(off)in(-184,184);v=(v&~65535)|((-176 if signed(off)<0 else 176)&65535)
                else:assert(rt,off)in((20,0x9c),(19,0xa8));v=(v&~65535)|(off-8)
            if rs==21 and off==0x30 and op in(49,57):
                assert rt in(4,6,8)and not refs;v=(v&~((31<<21)|65535))|(17<<21)|8;accum_rewrites+=1;kind='record-plus-48-equals-payload-plus-8'
            if w==0x46043202:v=0x46062202;commutations+=1;kind='finite-mul-operand-order'
        atoms.append(dict(source=i,insertion=None,word=v,refs=outrefs,kind=kind))
        if v!=w or outrefs!=refs:transforms.append(dict(source=i,kind=kind,old=hex(w),new=hex(v),old_refs=refs,new_refs=outrefs))
    assert len(omitted)==3 and root_lui==1 and sorted(field_loads)==[0,4,8]and commutations==1 and accum_rewrites==3
    assert len(atoms)==126 and len({a['source']for a in atoms if a['source']is not None})==124
    available=defaultdict(list)
    for j,a in enumerate(atoms):available[token(a['word'],a['refs'])].append(j)
    order=[];missing=[]
    for j,w in enumerate(wanted):
        key=token(w,truth_refs.get(4*j,[]))
        if not available[key]:missing.append(dict(retail_index=j,word=hex(w),refs=truth_refs.get(4*j,[])))
        else:order.append(available[key].pop(0))
    unused=[dict(atom=i,word=hex(atoms[i]['word']),refs=atoms[i]['refs'])for indices in available.values()for i in indices]
    if missing or unused:
        (p.O/'recipe-token-mismatch.json').write_text(json.dumps(dict(missing=missing,unused=unused),indent=2)+'\n');raise AssertionError((missing,unused))
    assert len(order)==len(set(order))==126
    source_to_output={atoms[at]['source']:j for j,at in enumerate(order)if atoms[at]['source']is not None};generated=[];generated_refs={}
    for j,at in enumerate(order):
        a=atoms[at];w=a['word']
        if branch(w):
            oldi=a['source'];target=oldi+1+signed(raw[oldi]);assert target in source_to_output;delta=source_to_output[target]-j-1;assert -32768<=delta<=32767;w=(w&~65535)|(delta&65535)
        generated.append(w)
        if a['refs']:generated_refs[4*j]=a['refs']
    assert generated==wanted and generated_refs==truth_refs
    assert p.normalized_pools(p.O/'before-owner.o')==p.normalized_pools(obj)
    row=dict(candidate=LABEL,source_sha256=report['source_sha256'],raw_owner_sha256=p.sha(obj),raw_words=127,normalized_words=126,raw_frame=184,normalized_frame=176,register_role_map=GMAP,omitted=omitted,insertions=2,FP_operand_commutations=1,accumulator_address_rewrites=3,resource_aliases={'D_80088B30':['D_80088B2C',4],'D_80088B34':['D_80088B2C',8]},atoms=atoms,target_order=order,transforms=transforms,normalized_words_unbound=generated,normalized_relocations=generated_refs,old_guard_ledger_unchanged=True,semantic_proof_complete=False,source_installed=False,matching_credit=0)
    (p.O/'normalization-recipe.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k not in('atoms','target_order','transforms','normalized_words_unbound','normalized_relocations')}),flush=True)

if __name__=='__main__':main()
