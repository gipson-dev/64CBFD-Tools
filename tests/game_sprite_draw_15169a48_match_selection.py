"""Close the observed schedule/GP allocation and associative OR tree, without growth."""
from tools.experiments.game_sprite_draw_15169a48_match import *
from tools import pad_generated_object as pg,pad_c_object as pc
import io
RAW=O/'candidate-v21-owner.o';ORIGINAL=O/'original-v6.o';GUARDS=O/'guards-v13.csv'
ORDER={73:84,82:73,84:82,90:101,93:96,94:93,95:94,96:95,97:90,98:97,99:98,101:99}
CYCLE=(9,10,11,24,15,12,13,14,25)
def field(w,shift,v):return (w&~(31<<shift))|(v<<shift)
def rename(w,mapping):
    op,rs=w>>26,w>>21&31
    shifts=(16,) if op==17 and rs in (0,4) else () if op==17 else (21,16,11) if op==0 else () if op in (2,3) else (21,16)
    for shift in shifts:
        if op in (49,53,57,61) and shift==16:continue
        w=field(w,shift,mapping.get(w>>shift&31,w>>shift&31))
    return w
def transfer(a,refs):
    assert len(a)==135 and a[0]==0x27bdff98 and a[132:]==(0x27bd0068,0x03e00008,0)
    assert sorted(ORDER)==sorted(ORDER.values())
    out=[];relocations={}
    mappings={73:{15:11},82:{25:10},84:{25:10},88:{14:9},89:{15:11},
        91:{14:9,24:12},92:{24:12,25:10},94:{12:11},95:{10:13},
        98:{12:13,10:11},99:{13:14},101:{13:14}}
    for i in range(135):
        j=ORDER.get(i,i);w=a[j]
        if i==93:
            assert w==0x01232825
            w=field(field(field(w,21,3),16,11),11,25)
        elif i==96:
            assert w==0x35e92ca0
            w=field(field(w,21,25),16,5)
        else:
            mapping=mappings.get(i,{})
            if 102<=i<=129:mapping={r:CYCLE[(k+1)%len(CYCLE)] for k,r in enumerate(CYCLE)}
            w=rename(w,mapping)
        out.append(w)
        if j*4 in refs:relocations[i*4]=refs[j*4]
    return tuple(out),relocations
def assemble(text,label):
    p=O/(label+'.s');o=O/(label+'.o');assert not p.exists() and not o.exists();p.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-march=vr4300','-mabi=32','-I',str(C/'include'),'-o',str(o),str(p)],capture_output=True,text=True)
    assert q.returncode==0,q.stderr;return o
def emit(raw,guards):return pg.emit_padded_assembly(raw,B/'conker/asm/196DB0.s',word_patches_path=guards,filename=OWNER)
def spec(rows):return ';'.join(k+':'+n for k,n in rows) if rows else '-'
def main():
    dest=O/'normalization-v13.json';assert not dest.exists() and not GUARDS.exists()
    data,refs=payload(RAW,FN);truth,tr=payload(ORIGINAL,FN)
    a,b=struct.unpack('>135I',data),struct.unpack('>135I',truth)
    out,rr=transfer(a,refs)
    assert out==b and rr==tr,[(i,hex(x),hex(y)) for i,(x,y) in enumerate(zip(out,b)) if x!=y]
    assert same_functions(O/'baseline-v2-owner.o',RAW,(FN,))==3
    assert normalized_pools(O/'baseline-v2-owner.o')==normalized_pools(RAW)
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())))
    f=io.StringIO(newline='');writer=csv.DictWriter(f,fieldnames=fields,lineterminator='\r\n' if head.endswith(b'\r\n') else '\n');count=0
    for i,(x,y) in enumerate(zip(a,out)):
        if x==y and refs.get(i*4,[])==rr.get(i*4,[]):continue
        writer.writerow(dict(filename=OWNER,function=FN,offset=hex(i*4),expected=hex(x),replacement=hex(y),
            expected_relocations=spec(refs.get(i*4,[])),replacement_relocations=spec(rr.get(i*4,[])),
            note='Normalize sprite draw schedule, temporary GP allocation and associative render-state OR',
            insert_after='',insert_after_relocations='',omit='false'));count+=1
    assert count==31,count
    (O/'guard-suffix-v13.csv').write_bytes(f.getvalue().encode());GUARDS.write_bytes(head+f.getvalue().encode())
    normal=assemble(emit(RAW,GUARDS),'normalized-v13')
    original=assemble(pg.emit_padded_assembly(O/'baseline-v2-owner.o',B/'conker/asm/196DB0.s',
        function_objects={FN:ORIGINAL},word_patches_path=B/'conker/retail_word_patches.us.csv',filename=OWNER),'original-substitution-v13')
    generic=assemble(pc.emit_padded_assembly(RAW,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=GUARDS),'generic-route-v13')
    assert normal.read_bytes()==original.read_bytes()==generic.read_bytes()
    assert payload(normal,FN)==payload(ORIGINAL,FN)
    assert same_functions(B/('conker/build/'+SOURCE+'.o'),normal,(FN,))==3
    assert normalized_pools(normal)==normalized_pools(B/('conker/build/'+SOURCE+'.o'))
    report=dict(passed=True,raw_words=135,retail_words=135,layout_words=138,trailing_alignment_words=3,
        raw_frame=104,retail_frame=104,direct_words=104,guard_rows=count,insertions=0,omissions=0,
        all_source_instructions_retained_once=True,changed_schedule_positions=len(ORDER),
        actual_byte_and_flag_private_homes_preserved=True,associative_OR_rewrite_sites=[93,96],
        register_cycle=list(CYCLE),call_FP_branch_and_other_memory_instruction_orders_fixed=True,
        private_flag_store_moves_before_independent_table_reads=True,
        full_relation_and_guest_native_caller_provider_qualification_still_required=True,
        complete_generated_generic_and_original_substitution_containers_byte_identical=True,
        raw_and_padded_neighbors_fixed=3,prior_owner_guards=0,pools_fixed=True,
        source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
