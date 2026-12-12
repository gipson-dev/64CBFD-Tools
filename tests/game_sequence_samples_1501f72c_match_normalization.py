"""Derive only proven schedule/register/zero roles and the original alignment nop."""
from tools.tests.game_sequence_samples_1501f72c_match_proof import *
import io

def main():
    dest=O/'normalization-v15.json';assert not dest.exists()and json.loads((O/'proof-v14.json').read_bytes())['passed']
    source=O/'original-reference-v15.s';obj=O/'original-reference-v15.o'
    assert not source.exists()and not obj.exists()
    source.write_text((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN))
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(obj),str(source)],cwd=C,capture_output=True,text=True)
    (O/'original-reference-v15.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr)
    rb,rr=payload(O/'candidate-v12c-owner.o',FN);ob,orr=payload(obj,FN)
    raw=tuple(bound_blob(rb,rr,SYMBOLS));truth=tuple(bound_blob(ob,orr,SYMBOLS))
    assert struct.pack('>344I',*truth)==(O/'original-target.bin').read_bytes()
    compare(raw,truth)
    keys=sorted({name for pairs in orr.values()for _,name in pairs});rebases=[]
    for low in(0,0x7FFC,0x8000,0xFFFC):
        anchors=dict(SYMBOLS,**{n:(0x15200000 if n.startswith('func_')else 0x80400000)+i*0x10000+low for i,n in enumerate(keys)})
        paths,rv,tv=compare(tuple(bound_blob(rb,rr,anchors)),tuple(bound_blob(ob,orr,anchors)))
        rebases.append(dict(low=hex(low),linear_paths=len(paths),raw_reachable_suffix=len(rv),retail_reachable_suffix=len(tv)))
    rejected=[]
    def control(label,predicate,edit,which='linear_semantic'):
        hits=[i for i,w in enumerate(raw)if predicate(i,w)];assert hits,label
        i=hits[0];bad=list(raw);bad[i]=edit(bad[i]);assert bad[i]!=raw[i]
        try:compare(tuple(bad),truth)
        except(AssertionError,TypeError,KeyError)as error:
            assert not(str(error).startswith('0x')and len(error.args)==1),(label,'unsupported opcode',str(error))
            rejected.append(dict(label=label,index=i,kind=which,old=f'{raw[i]:08X}',new=f'{bad[i]:08X}'))
        else:raise AssertionError(('Ineffective control',label))
    def immediate(label,op,rs,value,new):
        control(label,lambda i,w:i>=264 and w>>26==op and(w>>21&31)==rs and(w&65535)==value,lambda w:(w&0xFFFF0000)|(new&65535))
    control('signed-key-count',lambda i,w:i<152 and w>>26==37 and(w&65535)==0,lambda w:(w&0x03FFFFFF)|(33<<26),'literal_prefix')
    control('matrix-pointer',lambda i,w:i<152 and w==0x27A40048,lambda w:w+4,'literal_prefix')
    control('frame-size',lambda i,w:i==0,lambda w:w-8,'literal_prefix')
    immediate('time-pointer-field',35,24,4,8)
    immediate('time-end-word',49,2,4,8)
    immediate('first-X-point',49,29,0x60,0x64)
    immediate('first-X-base',49,29,0x54,0x58)
    immediate('first-Y-base',49,29,0x58,0x5C)
    immediate('first-Z-base',49,29,0x5C,0x58)
    immediate('Z-output-offset',57,3,8,4)
    immediate('return-private-word',35,29,0x78,0x7C)
    immediate('restored-S0',35,29,0x14,0x18)
    immediate('restored-RA',35,29,0x1C,0x18)
    control('span-subtraction',lambda i,w:i>=264 and w>>26==17 and(w>>21&31)==16 and(w&63)==1,lambda w:(w&~63)|0)
    control('conditional-division',lambda i,w:i>=264 and w>>26==17 and(w>>21&31)==16 and(w&63)==3,lambda w:(w&~63)|2)
    control('zero-assignment-source',lambda i,w:i>=264 and w>>26==17 and(w>>21&31)==16 and(w&63)==6,lambda w:w&~(31<<11))
    control('zero-branch-inversion',lambda i,w:i>=264 and w>>26==17 and(w>>21&31)==8,lambda w:w^(1<<16))
    before=(B/'conker/retail_word_patches.us.csv').read_bytes();columns=next(csv.reader(io.StringIO(before.decode())))
    assert not any(r['function']==FN for r in csv.DictReader(io.StringIO(before.decode())))
    old_owner=sum(r['filename']==OWNER for r in csv.DictReader(io.StringIO(before.decode())));assert old_owner==753
    rw=struct.unpack('>343I',rb);ow=struct.unpack('>344I',ob);rows=[]
    assert ow[284]==0 and 284*4 not in orr
    encode=lambda values:';'.join(k+':'+n for k,n in values)or'-'
    changed=0
    for i,a in enumerate(rw):
        j=i if i<284 else i+1;b=ow[j];ar=rr.get(4*i,[]);br=orr.get(4*j,[])
        different=a!=b or ar!=br
        changed+=different
        if different or i==283:
            row=dict(filename=OWNER,function=FN,offset=hex(4*i),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=encode(ar),replacement_relocations=encode(br),note='Normalize proved sequence sample scheduling, closed register roles and zero materialization',insert_after='',insert_after_relocations='',omit='false')
            if i==283:row['insert_after']='0x00000000';row['insert_after_relocations']='-'
            rows.append(row)
    stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=columns,lineterminator='\n').writerows(rows);added=stream.getvalue().encode()
    (O/'guard-additions-v15.csv').write_bytes(added);(O/'selected-guards-v15.csv').write_bytes(before+added)
    (O/'derived-v15.bin').write_bytes(ob);(O/'derived-v15-relocations.json').write_text(json.dumps(orr,indent=2)+'\n')
    row=dict(passed=True,function=FN,raw_words=343,retail_words=344,frame=136,guard_rows=len(rows),direct_same_slot_words=sum(a==b for a,b in zip(raw,truth)),raw_words_retained_after_insert=343-changed,insertions=1,inserted_instruction='nop at retail word284',omissions=0,retired_rows=0,slot_growth=0,prior_owner_guards=old_owner,all_prior_CSV_bytes_unchanged_prefix=True,rebased_symbol_sets=rebases,literal_prefix_rejects=sum(r['kind']=='literal_prefix'for r in rejected),linear_semantic_rejects=sum(r['kind']=='linear_semantic'for r in rejected),effective_controls=rejected,source_SHA256=sha(O/'candidate-v12c.c'),raw_SHA256=sha(O/'candidate-v12c-owner.o'),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='effective_controls'}),flush=True)
if __name__=='__main__':main()
