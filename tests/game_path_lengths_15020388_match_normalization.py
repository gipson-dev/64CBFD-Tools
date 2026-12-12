"""Check the closed prefix/tail roles and symbolic FP region before guard derivation."""
from tools.tests.game_path_lengths_15020388_match_proof import *
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
import io
CAPTURE_MAP={0x98:0x9C,0xAC:0xB0,0xB0:0xB4,0xB4:0xB8}
def closure(raw,truth):
    assert len(raw)==len(truth)==316 and raw[0]==truth[0]==0x27BDFEA0
    fixed=list(raw)
    for i in(19,20,27):
        w=fixed[i];op=w>>26
        if op==0:
            if(w>>16&31)==3:w=(w&~(31<<16))|(2<<16)
            if(w>>21&31)==3:w=(w&~(31<<21))|(2<<21)
            if(w>>11&31)==3:w=(w&~(31<<11))|(2<<11)
        fixed[i]=w
    assert fixed[42]==truth[45]and fixed[45]==truth[42];fixed[42],fixed[45]=fixed[45],fixed[42]
    for i in(52,60,68,69,71,74,76,77,284):
        w=fixed[i];assert w>>26 in(35,43)and(w>>21&31)==29 and(w&65535)in CAPTURE_MAP
        fixed[i]=(w&0xFFFF0000)|CAPTURE_MAP[w&65535]
    for i in(37,84,290,294):
        w=fixed[i]
        if i==37:assert w==0x4480B000;fixed[i]=0x4480A000
        else:assert w>>26==57 and(w>>16&31)==22;fixed[i]=(w&~(31<<16))|(20<<16)
    assert fixed[:85]==list(truth[:85]),('opening roles',[(i,hex(a),hex(b))for i,(a,b)in enumerate(zip(fixed[:85],truth[:85]))if a!=b])
    assert fixed[275:]==list(truth[275:]),('tail roles',[(i+275,hex(a),hex(b))for i,(a,b)in enumerate(zip(fixed[275:],truth[275:]))if a!=b])
    # All changed floating arithmetic lies inside the proved cubic/linear region.
    for c in(Case(2,2,0,0),Case(3,3,0,0,1,2,8),Case(4,3,0,1),Case(5,5,0,2)):
        compare(raw,truth,c)
    return True
def main():
    dest=O/'normalization-v30.json';assert not dest.exists()and json.loads((O/'proof-v27.json').read_bytes())['passed']
    # V29 compiled both profiles before a summary-only relocation binder failed.
    # Preserve those completed artifacts; run a new complete recipe and binder.
    raw,aux=evaluate(O/'candidate-v29.c','selected-full-v30');assert payload(raw,FN)==payload(O/'candidate-v29-owner.o',FN)
    assert same_functions(raw,O/'baseline-v3-owner.o',(FN,))==56
    assert payload(aux,HELPER)==payload(O/'baseline-v3-unrolled-owner.o',HELPER)
    rb,rr=payload(raw,FN);ob=(O/'original-target.bin').read_bytes();truth=struct.unpack('>316I',ob)
    original=O/'original-reference-v30.s';original.write_text((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN));obj=original.with_suffix('.o')
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(obj),str(original)],cwd=C,capture_output=True,text=True);original.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr)
    tb,tr=payload(obj,FN);assert struct.pack('>316I',*bound_blob(tb,tr,SYMBOLS))==ob
    rw=tuple(bound_blob(rb,rr,dict(SYMBOLS,**{'.rodata':0x800969E0})));closure(rw,truth)
    controls=[]
    changes=[('frame',0,lambda w:w-8),('key-count-signedness',25,lambda w:w),('private-matrix',61,lambda w:w+4),('flag-offset',65,lambda w:w-2),('runtime-pointer-home',72,lambda w:w-4),('outer-cursor',279,lambda w:w+4)]
    # Explicit known valid instructions make controls discriminate semantics,
    # rather than benefiting from an unsupported-opcode exception.
    changes=[x for x in changes if x[0]!='key-count-signedness']
    for name,pred,edit in[
        ('negative-half-constant',lambda i,w:85<=i<106 and w==0x3C01BF00,lambda w:w^0x8000),
        ('coefficient-X-source',lambda i,w:106<=i<120 and w>>26==49 and(w>>21&31)==3 and(w&65535)==0,lambda w:w+4),
        ('cubic-coefficient-home',lambda i,w:175<=i<190 and w>>26==49 and(w&65535)==0xDC,lambda w:w+4),
        ('sample-X-store',lambda i,w:188<=i<240 and w>>26==57 and(w>>21&31)==2 and(w&65535)==0,lambda w:w+4),
        ('sample-Z-store',lambda i,w:188<=i<240 and w>>26==57 and(w>>21&31)==2 and(w&65535)==8,lambda w:w-4),
        ('step-address',lambda i,w:240<=i<258 and w>>26==49 and(w&65535)==0x69E8,lambda w:w-4),
        ('sqrt-operation',lambda i,w:240<=i<258 and w>>26==17 and(w&63)==4,lambda w:(w&~63)|6),
        ('linear-first-point',lambda i,w:258<=i<275 and w>>26==49 and(w&65535)==0x148,lambda w:w-4),
        ('duration-offset',lambda i,w:i==294,lambda w:w+4),
        ('cache-offset',lambda i,w:i==297,lambda w:w-1)]:
        hits=[i for i,w in enumerate(rw)if pred(i,w)];assert hits,name;changes.append((name,hits[0],edit))
    for name,i,edit in changes:
        bad=list(rw);bad[i]=edit(bad[i]);assert bad[i]!=rw[i],name
        try:closure(tuple(bad),truth)
        except(AssertionError,KeyError,TypeError)as e:controls.append(dict(name=name,index=i,reason=str(e)[:160]))
        else:raise AssertionError(('ineffective control',name))
    # Constant-pool payload is exactly the existing protected retail values.
    from tools.tests.game_owner_pool import sections
    assert sections(raw)['.rodata'][1]==bytes.fromhex('3c23d70a3c23d70a3c23d70a00000000')
    before=(B/'conker/retail_word_patches.us.csv').read_bytes();columns=next(csv.reader(io.StringIO(before.decode())));old=list(csv.DictReader(io.StringIO(before.decode())));assert sum(r['filename']==OWNER for r in old)==802 and not any(r['function']==FN for r in old)
    encode=lambda rows:';'.join(k+':'+n for k,n in rows)or'-'
    rows=[]
    for i,(a,b)in enumerate(zip(struct.unpack('>316I',rb),struct.unpack('>316I',tb))):
        ar,br=rr.get(4*i,[]),tr.get(4*i,[])
        if a==b and ar==br:continue
        rows.append(dict(filename=OWNER,function=FN,offset=hex(4*i),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=encode(ar),replacement_relocations=encode(br),note='Normalize proved path-length FP register schedule, closed capture homes and retail literal pool bindings',insert_after='',insert_after_relocations='',omit='false'))
    stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=columns,lineterminator='\n').writerows(rows);suffix=stream.getvalue().encode();(O/'guard-additions-v30.csv').write_bytes(suffix);(O/'selected-guards-v30.csv').write_bytes(before+suffix)
    row=dict(passed=True,raw_words=316,retail_words=316,frame=352,whole_owner_functions=57,preserved_main_neighbors=56,FFE8_auxiliary_payload_unchanged=True,prefix_closed_words=85,tail_closed_words=41,symbolic_FP_region=[85,275],capture_home_map={hex(a):hex(b)for a,b in CAPTURE_MAP.items()},same_frame_and_escaped_point_pointer=True,guard_rows=len(rows),direct_bound_words=sum(a==b for a,b in zip(rw,truth)),prior_owner_guards=802,insertions=0,omissions=0,retirements=0,slot_growth=0,new_literal_bytes_mapped_to_existing_protected_words=12,effective_controls=controls,source_SHA256=sha(O/'candidate-v29.c'),raw_SHA256=sha(raw),aux_SHA256=sha(aux),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='effective_controls'}),flush=True)
if __name__=='__main__':main()
