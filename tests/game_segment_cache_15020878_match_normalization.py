"""Derive fail-closed guards only after complete semantic and saved-role proof."""
from tools.tests.game_segment_cache_15020878_match_proof import *
from tools.tests.game_owner_pool import sections
import io
RAW=O/'selected-full-v20-unrolled-owner.o'
CAPTURE_MAP={0x94:0x84,0x11B:0xCF,0x11C:0x98}
def closure(raw,truth):
    assert len(raw)==len(truth)==403 and raw[0]==truth[0]==0x27BDFEE0
    saved=lambda words:sorted(w for w in words if w>>26==61 or w>>26==53 or w>>26==43 and(w>>16&31)in(16,31) and(w>>21&31)==29)
    assert saved(raw)==saved(truth),('saved register roles')
    # Every case uses independent float item words and independent child XYZ
    # values. Their bytewise public store order, input read multiset, saved ABI,
    # complete coefficient/position/point arrays and call interface must agree.
    for c in proof_cases():compare(raw,truth,c)
    return True
def main():
    dest=O/'normalization-v23.json';assert not dest.exists() and json.loads((O/'proof-v22.json').read_bytes())['passed']
    rb,rr=payload(RAW,FN);ob=(O/'original-target.bin').read_bytes();truth=struct.unpack('>403I',ob)
    original=O/'original-reference-v23.s';original.write_text((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN));obj=original.with_suffix('.o')
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(obj),str(original)],cwd=C,capture_output=True,text=True);original.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr)
    tb,tr=payload(obj,FN);assert struct.pack('>403I',*bound_blob(tb,tr,SYMBOLS))==ob
    rw=tuple(bound_blob(rb,rr,dict(SYMBOLS,**{'.rodata':0x800969E0})));closure(rw,truth)
    changes=[]
    for name,pred,edit in[
        ('frame',lambda i,w:i==0,lambda w:w-8),
        ('escaped-private-points',lambda i,w:i<60 and w>>26==9 and(w>>21&31)==29 and(w>>16&31)==4 and(w&65535)==0xE8,lambda w:w+4),
        ('frame-count-subtract',lambda i,w:i<40 and w>>26==9 and(w&65535)==65535,lambda w:w-1),
        ('key-flag-offset',lambda i,w:i<60 and w>>26==37 and(w&65535)==6,lambda w:w-2),
        ('captured-flag-home',lambda i,w:i<65 and w>>26==35 and(w>>21&31)==29 and(w&65535)==0x94,lambda w:w-4),
        ('captured-distance-home',lambda i,w:i<65 and w>>26==49 and(w>>21&31)==29 and(w&65535)==0x11C,lambda w:w-4),
        ('negative-half-constant',lambda i,w:55<i<85 and w==0x3C01BF00,lambda w:w^0x8000),
        ('point-coordinate-input',lambda i,w:65<i<100 and w>>26==49 and(w>>21&31)!=29 and(w&65535)==0,lambda w:w+4),
        ('runtime-coefficient-base',lambda i,w:100<i<180 and w>>26==57 and(w>>21&31)!=29 and(w&65535)==8,lambda w:w+4),
        ('runtime-coefficient-tangent',lambda i,w:100<i<180 and w>>26==57 and(w>>21&31)!=29 and(w&65535)==20,lambda w:w+4),
        ('runtime-coefficient-quadratic',lambda i,w:100<i<180 and w>>26==57 and(w>>21&31)!=29 and(w&65535)==32,lambda w:w+4),
        ('runtime-coefficient-cubic',lambda i,w:100<i<180 and w>>26==57 and(w>>21&31)!=29 and(w&65535)==44,lambda w:w+4),
        ('sample-buffer-start',lambda i,w:200<i<230 and w>>26==9 and(w>>21&31)==29 and(w&65535)==0xD0,lambda w:w+4),
        ('cubic-X-home',lambda i,w:200<i<240 and w>>26==49 and(w>>21&31)==29 and(w&65535)==0x9C,lambda w:w+4),
        ('sample-Z-store',lambda i,w:230<i<285 and w>>26==57 and(w>>21&31)!=29 and(w&65535)==8,lambda w:w-4),
        ('square-root-operation',lambda i,w:240<i<290 and w>>26==17 and(w&63)==4,lambda w:(w&~63)|6),
        ('linear-divisor',lambda i,w:280<i<320 and w==0x3C0142CA,lambda w:w-2),
        ('linear-next-item',lambda i,w:280<i<320 and w>>26==49 and(w>>21&31)!=29 and(w&65535)==4,lambda w:w-4),
        ('linear-output-third',lambda i,w:320<i<390 and w>>26==57 and(w&65535)==8,lambda w:w+4),
        ('cached-frame-byte',lambda i,w:370<i<403 and w>>26==40 and(w&65535)==60,lambda w:w+1),
    ]:
        hits=[i for i,w in enumerate(rw)if pred(i,w)];assert hits,name;changes.append((name,hits[0],edit))
    controls=[]
    for name,i,edit in changes:
        bad=list(rw);bad[i]=edit(bad[i]);assert bad[i]!=rw[i]
        try:closure(tuple(bad),truth)
        except(AssertionError,KeyError,TypeError)as e:controls.append(dict(name=name,index=i,reason=str(e)[:160]))
        else:raise AssertionError(('ineffective control',name))
    assert sections(RAW)['.rodata'][1]==bytes.fromhex('3c23d70a3c23d70a3c23d70a3c23d70a')
    before=(B/'conker/retail_word_patches.us.csv').read_bytes();columns=next(csv.reader(io.StringIO(before.decode())));old=list(csv.DictReader(io.StringIO(before.decode())));assert sum(r['filename']==OWNER for r in old)==966 and not any(r['function']==FN for r in old)
    encode=lambda rows:';'.join(k+':'+n for k,n in rows)or'-'
    rows=[]
    for i,(a,b)in enumerate(zip(struct.unpack('>403I',rb),struct.unpack('>403I',tb))):
        ar,br=rr.get(4*i,[]),tr.get(4*i,[])
        if a==b and ar==br:continue
        rows.append(dict(filename=OWNER,function=FN,offset=hex(4*i),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=encode(ar),replacement_relocations=encode(br),note='Normalize proved segment-cache register scheduling, closed private captures and original literal binding',insert_after='',insert_after_relocations='',omit='false'))
    stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=columns,lineterminator='\n').writerows(rows);suffix=stream.getvalue().encode();(O/'guard-additions-v23.csv').write_bytes(suffix);(O/'selected-guards-v23.csv').write_bytes(before+suffix)
    row=dict(passed=True,raw_words=403,retail_words=403,frame=288,whole_owner_functions=57,preserved_main_neighbors=56,preserved_aux_neighbors=56,FFE8_auxiliary_payload_unchanged=True,whole_bounded_symbolic_FP_and_public_state_proof=True,independent_item_words=64,independent_child_coordinate_words=12,capture_home_map={hex(a):hex(b)for a,b in CAPTURE_MAP.items()},same_natural_frame_and_escaped_point_pointer=True,guard_rows=len(rows),raw_words_untouched=403-len(rows),direct_bound_words=sum(a==b for a,b in zip(rw,truth)),prior_owner_guards=966,insertions=0,omissions=0,retirements=0,slot_growth=0,new_raw_literal_bytes_mapped_to_existing_protected_word=4,effective_controls=controls,source_SHA256=sha(O/'candidate-v20.c'),selected_aux_SHA256=sha(RAW),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='effective_controls'}),flush=True)
if __name__=='__main__':main()
