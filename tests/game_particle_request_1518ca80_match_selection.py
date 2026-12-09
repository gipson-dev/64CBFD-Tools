"""Close only the temporary GP allocation and one commutative packed-word add."""
from tools.experiments.game_particle_request_1518ca80_match import *
from tools import pad_generated_object as pg,pad_c_object as pc
import io
RAW=O/'candidate-v40-owner.o';ORIGINAL=O/'original-v3.o';GUARDS=O/'guards-v22.csv'
CYCLE=(8,9,10,11,12,13,14,15,24,25)
def field(w,shift,v):return (w&~(31<<shift))|(v<<shift)
def reg(w,shift,m):return field(w,shift,m.get(w>>shift&31,w>>shift&31))
def transfer(a,refs):
    assert len(a)==138 and a[0]==0x27bdff98 and a[135:]==(0x27bd0068,0x03e00008,0)
    out=[]
    for i,w in enumerate(a):
        if 72<=i<=132:
            step=1 if i<78 else 2 if i<84 else 3
            mapping={r:CYCLE[(j+step)%len(CYCLE)] for j,r in enumerate(CYCLE)}
            if i in (123,124):mapping[24]=10
            op,rs=w>>26,w>>21&31
            if op==17:
                if rs==0:w=reg(w,16,mapping)
            elif op==0:
                for shift in (21,16,11):w=reg(w,shift,mapping)
            elif op not in (2,3):
                w=reg(w,21,mapping)
                if op not in (49,53,57,61):w=reg(w,16,mapping)
            if i==124:
                assert a[i]==0x030f4021 and w==0x01485821
                left,right=w>>21&31,w>>16&31
                w=field(field(w,21,right),16,left)
        out.append(w)
    return tuple(out),dict(refs)
def assemble(text,label):
    asm=O/(label+'.s');obj=O/(label+'.o');assert not asm.exists() and not obj.exists();asm.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-march=vr4300','-mabi=32','-I',str(C/'include'),'-o',str(obj),str(asm)],capture_output=True,text=True)
    assert q.returncode==0,q.stderr;return obj
def emit(raw,guards):return pg.emit_padded_assembly(raw,B/'conker/asm/1B9F30.s',word_patches_path=guards,filename=OWNER)
def spec(rows):return ';'.join(k+':'+n for k,n in rows) if rows else '-'
def main():
    dest=O/'normalization-v22.json';assert not dest.exists() and not GUARDS.exists()
    data,refs=payload(RAW,FN);truth,tr=payload(ORIGINAL,FN);a=struct.unpack('>138I',data);b=struct.unpack('>138I',truth)
    out,rr=transfer(a,refs);assert out==b and rr==tr,[(i,hex(x),hex(y)) for i,(x,y) in enumerate(zip(out,b)) if x!=y]
    assert same_functions(O/'baseline-v2-owner.o',RAW,excluded=(FN,))==1
    assert normalized_pools(O/'baseline-v2-owner.o')==normalized_pools(RAW)
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())))
    f=io.StringIO(newline='');writer=csv.DictWriter(f,fieldnames=fields,lineterminator='\r\n' if head.endswith(b'\r\n') else '\n');count=0
    for i,(x,y) in enumerate(zip(a,out)):
        if x==y:continue
        writer.writerow(dict(filename=OWNER,function=FN,offset=hex(i*4),expected=hex(x),replacement=hex(y),
            expected_relocations=spec(refs.get(i*4,[])),replacement_relocations=spec(rr.get(i*4,[])),
            note='Normalize temporary GP allocation and commutative packed-word addition',insert_after='',insert_after_relocations='',omit='false'))
        count+=1
    assert count==45
    (O/'guard-suffix-v22.csv').write_bytes(f.getvalue().encode());GUARDS.write_bytes(head+f.getvalue().encode())
    normal=assemble(emit(RAW,GUARDS),'normalized-v22')
    original=assemble(pg.emit_padded_assembly(O/'baseline-v2-owner.o',B/'conker/asm/1B9F30.s',
        function_objects={FN:ORIGINAL},word_patches_path=B/'conker/retail_word_patches.us.csv',filename=OWNER),'original-substitution-v22')
    assert normal.read_bytes()==original.read_bytes()
    generic=assemble(pc.emit_padded_assembly(RAW,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=GUARDS),'generic-route-v22')
    assert payload(normal,FN)==payload(generic,FN)==payload(ORIGINAL,FN)
    assert parse_object(normal)==parse_object(generic)
    assert normalized_pools(normal)==normalized_pools(generic)==normalized_pools(B/('conker/build/'+SOURCE+'.o'))
    assert same_functions(B/('conker/build/'+SOURCE+'.o'),normal,excluded=(FN,))==1
    result=dict(passed=True,raw_words=138,retail_words=138,raw_frame=104,retail_frame=104,direct_words=93,guard_rows=45,
        insertions=0,omissions=0,instruction_permutations=0,private_object_role_relocations=0,
        all_raw_words_retained_once=True,GP_cycle=list(CYCLE),fraction_value_lifetime_rotations=[1,2,3],
        final_load_temp_24_to_10_after_prior_value_dead=True,commutative_add_word_index=124,
        FP_words_stack_offsets_branches_calls_and_relocations_unchanged=True,
        whole_generated_owner_equals_independent_original_substitution=True,
        generic_complete_container_byte_identical=normal.read_bytes()==generic.read_bytes(),
        raw_and_padded_neighbor_functions_fixed=1,prior_owner_guards_fixed=10,pools_fixed=True,
        packet_extent=56,natural_unspecified_packet_padding=[51,54,55],
        source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
