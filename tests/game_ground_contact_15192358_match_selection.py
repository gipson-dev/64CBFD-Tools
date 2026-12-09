"""Normalize only a closed frame allocation and two independent load schedules."""
from pathlib import Path
import io,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tools.experiments.game_ground_contact_15192358_match import *
from tools import pad_c_object as pc,pad_generated_object as pg

RAW=O/'candidate-v10-owner.o';ORIGINAL=O/'original-v3.o';GUARDS=O/'guards-v14.csv'
STACK=((0,0,0x48,'outgoing arguments'),(0x4c,0x4c,12,'saved GP and return'),(0x68,0x5c,4,'duration sample'),
       (0x6c,0x6c,4,'final float sample'),(0x74,0x68,4,'second direction sample'),(0x78,0x64,4,'first direction sample'),
       (0x7c,0x70,12,'velocity'),(0x88,0x7c,12,'position'),(0x97,0x8f,1,'keep byte'),(0x9c,0x94,4,'incoming context'))

def assemble(text,label):
    asm=O/(label+'.s');obj=O/(label+'.o');assert not asm.exists() and not obj.exists();asm.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-march=vr4300','-mabi=32','-I',str(C/'include'),'-o',str(obj),str(asm)],capture_output=True,text=True)
    assert q.returncode==0,q.stderr;return obj
def spec(rows):return ';'.join(k+':'+n for k,n in rows) if rows else '-'
def emit(raw,guards):return pc.emit_padded_assembly(raw,B/'conker/retail_layout.us.txt',OWNER,rodata_symbol='jtbl_800A811C',word_patches_path=guards)
def map_offset(offset,size=1):
    matches=[(old,new,n,label) for old,new,n,label in STACK if old<=offset and offset+size<=old+n]
    assert len(matches)==1,('Unclassified stack access',hex(offset),size)
    old,new,_,_=matches[0];return new+offset-old
def transfer(words,refs):
    words=list(words);refs={k:list(v) for k,v in refs.items()};assert len(words)==137 and words[0]==0x27bdff68 and words[-1]==0x27bd0098
    # Two load-only windows; their temporary AT base is killed at the next word.
    for first,permutation,next_word in((52,(3,4,0,1,2),0x3c01447a),(84,(3,4,2,0,1),0x24010015)):
        assert words[first+5]==next_word
        block=words[first:first+5];rblock=[refs.get(4*(first+i),[]) for i in range(5)]
        allowed=(15,35,49,17)
        assert all(w>>26 in allowed for w in block)
        assert not any(w>>26==17 and w>>21&31!=4 for w in block)
        words[first:first+5]=[block[i] for i in permutation]
        for j,i in enumerate(permutation):
            refs.pop(4*(first+j),None)
            if rblock[i]:refs[4*(first+j)]=rblock[i]
    stack_sites=[]
    for i,w in enumerate(words):
        op,rs,rt=w>>26,w>>21&31,w>>16&31
        if i in(0,136):continue
        if rs==29 and op in(9,0x20,0x23,0x24,0x28,0x2b,0x31,0x39):
            size=1 if op in(9,0x20,0x24,0x28) else 4;old=w&65535;new=map_offset(old,size)
            words[i]=(w&0xffff0000)|new;stack_sites.append((i,old,new,size))
    words[0]=0x27bdff70;words[136]=0x27bd0090
    return tuple(words),refs,stack_sites
def main():
    dest=O/'normalization-v14.json';assert not dest.exists() and not GUARDS.exists()
    data,refs=payload(RAW,FN);truth,truthrefs=payload(ORIGINAL,FN);a=struct.unpack('>137I',data);b=struct.unpack('>137I',truth)
    for side in(0,1):
        occupied=[]
        for row in STACK:
            base=row[side];occupied.extend(range(base,base+row[2]))
        assert len(occupied)==len(set(occupied))
    related,newrefs,sites=transfer(a,refs);assert related==b and newrefs==truthrefs
    assert sites
    assert {i for i,_,_,_ in sites}=={i for i,w in enumerate(related) if i not in(0,136) and w>>21&31==29}
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())));out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\r\n' if head.endswith(b'\r\n') else '\n');changed=[]
    for i,(x,y) in enumerate(zip(a,b)):
        old=refs.get(4*i,[]);new=truthrefs.get(4*i,[])
        if x==y and old==new:continue
        writer.writerow(dict(filename=OWNER,function=FN,offset=hex(i*4),expected=hex(x),replacement=hex(y),expected_relocations=spec(old),replacement_relocations=spec(new),
            note='Normalize closed ground-contact frame and independent constant loads',insert_after='',insert_after_relocations='',omit='false'));changed.append(i)
    assert len(changed)==28,changed
    (O/'guard-suffix-v14.csv').write_bytes(out.getvalue().encode());GUARDS.write_bytes(head+out.getvalue().encode())
    normalized=assemble(emit(RAW,GUARDS),'normalized-v14')
    template=assemble(pc.emit_padded_assembly(O/'baseline-v2-owner.o',B/'conker/retail_layout.us.txt',OWNER,rodata_symbol='jtbl_800A811C',function_objects={FN:ORIGINAL},word_patches_path=B/'conker/retail_word_patches.us.csv'),'original-substitution-v14')
    assert normalized.read_bytes()==template.read_bytes()
    generated=assemble(pg.emit_padded_assembly(RAW,B/'conker/asm/1BF090.s',word_patches_path=GUARDS,filename=OWNER,rodata_symbol='jtbl_800A811C'),'generated-route-v14')
    assert payload(normalized,FN)==payload(generated,FN)==payload(ORIGINAL,FN)
    before=B/('conker/build/'+SOURCE+'.o');fixed=same_functions(before,normalized,excluded=(FN,));assert normalized_pools(before)==normalized_pools(normalized)
    result=dict(passed=True,raw_words=137,retail_words=137,raw_frame=152,retail_frame=144,direct_words=110,guard_rows=len(changed),changed_indices=changed,
        stack_map=STACK,stack_access_sites=sites,whole_stream_frame_and_load_relation=True,normalization_owner_equals_independent_original_substitution=True,
        generic_and_generated_routes_literal_root=True,prior_owner_guards=0,prior_guard_prefix_unchanged=GUARDS.read_bytes().startswith(head),
        other_padded_functions_fixed=fixed,pools_fixed=True,insertions=0,omissions=0,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in('stack_map','stack_access_sites')}),flush=True)
if __name__=='__main__':main()
