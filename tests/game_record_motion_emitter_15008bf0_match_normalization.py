"""Reject semantic controls before deriving every relocation-aware schedule/layout guard."""
from tools.tests.game_record_motion_emitter_15008bf0_match_proof import *
import io
def main():
    dest=O/'normalization-v28.json';assert not dest.exists()
    assert json.loads((O/'proof-v29.json').read_bytes())['passed']
    original=O/'original-reference-v28.o';assert not original.exists()
    qualified=O/'original-reference-v28.s';assert not qualified.exists();qualified.write_text((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN))
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(original),str(qualified)],cwd=C,capture_output=True,text=True)
    (O/'original-reference-v28.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr
    rb,rr=payload(O/'candidate-v26-owner.o',FN);ob,orr=payload(original,FN)
    assert len(rb)==464 and len(ob)==468
    raw=tuple(bound_blob(rb,rr,SYMBOLS));truth=tuple(bound_blob(ob,orr,SYMBOLS));assert struct.pack('>117I',*truth)==(O/'original-target.bin').read_bytes()
    fresh=[]
    globals_=[f'D_80095B{n:02X}' for n in range(0x40,0x58,4)]
    for bias in (0,0x10010,0x7FF0,0x18010):
        syms=dict(SYMBOLS,**{name:(SYMBOLS[name]+bias)&0xFFFFFFFF for name in globals_})
        a,b=compare(tuple(bound_blob(rb,rr,syms)),tuple(bound_blob(ob,orr,syms)))
        fresh.append(dict(raw_reachable_words=len(a.visits),retail_reachable_words=len(b.visits),paths=1))
    unbound=struct.unpack('>116I',rb);mutants=[]
    def change(label,predicate,edit):
        hits=[i for i,w in enumerate(unbound) if predicate(w)];assert hits,(label,'no instruction')
        i=hits[0];bad=list(raw);bad[i]=edit(bad[i]);mutants.append((label,i,bad))
    def load(label,op,rs,imm,new):
        change(label,lambda w:w>>26==op and (w>>21&31)==rs and (w&65535)==imm,lambda w:(w&0xFFFF0000)|(new&65535))
    load('wrong-X-position',33,16,0,2)
    load('wrong-Y-position',33,16,2,4)
    load('wrong-Z-position',33,16,4,2)
    load('wrong-signed-field06',33,16,6,8)
    load('wrong-flag-byte',36,16,0x16,0x17)
    load('wrong-enabled-byte',36,16,0x1B,0x1A)
    load('wrong-first-angle-float',49,16,0x10,0x0C)
    load('wrong-second-angle-float',49,16,0x0C,0x10)
    load('wrong-first-output-address',9,29,40,44)
    load('wrong-descriptor-address',9,29,48,52)
    change('unsigned-X-coordinate',lambda w:w>>26==33 and (w>>21&31)==16 and (w&65535)==0,lambda w:(w&0x03FFFFFF)|(37<<26))
    change('wrong-frame',lambda w:w==0x27BDFF80,lambda w:0x27BDFF88)
    change('wrong-saved-RA-home',lambda w:w==0x8FBF001C,lambda w:0x8FBF0018)
    change('wrong-result',lambda w:w==0x24020001,lambda w:0x24020000)
    change('wrong-descriptor-count',lambda w:w>>26==9 and (w>>21&31)==0 and (w&65535)==100,lambda w:(w&0xFFFF0000)|101)
    rejected=[]
    for label,index,bad in mutants:
        assert tuple(bad)!=raw
        try:compare(tuple(bad),truth)
        except (AssertionError,KeyError,TypeError) as error:
            assert '0x'!=str(error)[:2],('Unsupported-instruction control',label,str(error))
            rejected.append(dict(label=label,index=index,original=f'{raw[index]:08X}',mutant=f'{bad[index]:08X}'))
        else:raise AssertionError(('Ineffective semantic control',label))
    assert len(rejected)==15
    before=(B/'conker/retail_word_patches.us.csv').read_bytes();columns=next(csv.reader(io.StringIO(before.decode())))
    assert before.endswith(b'\n') and not any(r['filename']==OWNER for r in csv.DictReader(io.StringIO(before.decode())))
    encode=lambda refs:';'.join(k+':'+name for k,name in refs) or '-'
    original_words=struct.unpack('>117I',ob);rows=[]
    for i,(a,b) in enumerate(zip(unbound,original_words)):
        ar,br=rr.get(4*i,[]),orr.get(4*i,[])
        if a!=b or ar!=br:
            rows.append(dict(filename=OWNER,function=FN,offset=hex(4*i),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=encode(ar),replacement_relocations=encode(br),note='Normalize proved emitter private-frame padding, register roles, coefficient address materialization and independent schedule',insert_after='',insert_after_relocations='',omit='false'))
    assert original_words[116]==0 and 116*4 not in orr
    assert rows[-1]['offset']==hex(115*4) and rows[-1]['replacement']=='0x03E00008'
    rows[-1]['insert_after']='0x00000000';rows[-1]['insert_after_relocations']='-'
    out=io.StringIO(newline='');csv.DictWriter(out,fieldnames=columns,lineterminator='\n').writerows(rows);added=out.getvalue().encode()
    (O/'guard-additions-v28.csv').write_bytes(added);(O/'selected-guards-v28.csv').write_bytes(before+added)
    (O/'derived-v28.bin').write_bytes(ob);(O/'derived-v28-relocations.json').write_text(json.dumps(orr,indent=2)+'\n')
    row=dict(passed=True,function=FN,source_SHA256=sha(O/'candidate-v26.c'),raw_SHA256=sha(O/'candidate-v26-owner.o'),original_object_SHA256=sha(original),raw_words=116,retail_body_words=117,slot_words=120,raw_frame=128,retail_frame=120,raw_direct_same_slot_words=16,direct_bound_slot_words=sum(a==b for a,b in zip(raw+(0,)*4,truth+(0,)*3)),guard_rows=len(rows),normalizations=fresh,effective_semantic_controls=rejected,all_previous_guard_bytes_unchanged_prefix=True,prior_owner_guards=0,retired_rows=0,CSV_insertions=1,CSV_omissions=0,explicit_inserted_retail_return_delay_NOP=True,raw_padding_words=4,retail_alignment_words=3,no_function_slot_growth=True,source_installed=False,new_matching_credit=0,scope=__doc__)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items() if k!='effective_semantic_controls'}),flush=True)
if __name__=='__main__':main()
