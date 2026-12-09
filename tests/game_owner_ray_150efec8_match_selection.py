"""Normalize the closed constructor packet placement and equal-value store order."""
from tools.experiments.game_owner_ray_150efec8_match import *
from tools import pad_c_object as pc,pad_generated_object as pg
import io
RAW=O/'candidate-v17-owner.o';ORIGINAL=O/'original-v3.o';GUARDS=O/'guards-v18.csv'
def assemble(text,label):
    asm=O/(label+'.s');obj=O/(label+'.o');assert not asm.exists() and not obj.exists();asm.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-march=vr4300','-mabi=32','-I',str(C/'include'),'-o',str(obj),str(asm)],capture_output=True,text=True);assert q.returncode==0,q.stderr;return obj
def emit(raw,guards):return pg.emit_padded_assembly(raw,B/'conker/asm/11C2B0.s',word_patches_path=guards,filename=OWNER)
def spec(rows):return ';'.join(k+':'+n for k,n in rows) if rows else '-'
def related_offset(i,old):
    if i in(130,131):assert old==0x30;return 0xf4
    if i in(9,12,13,15,127):assert 0xec<=old<0xf8;return old-0xb8
    if 0x8c<=old<0xf8:
        rel=old-0x8c
        perm={0:4,4:0,8:12,12:8,0x24:0x24,0x28:0x34,0x2c:0x28,0x30:0x38,0x34:0x2c,0x38:0x3c,0x3c:0x30,0x40:0x40}
        return 0x98+(rel if i==93 else perm.get(rel,rel))
    if i in(105,106):assert old in(0x48,0x4c);return 0xa0-old
    if 0x34<=old<0x8c:return old+12
    return old

def transfer(a,refs):
    assert len(a)==137 and a[0]==0x27bdff08 and a[134]==0x27bd00f8
    out=list(a);sites=[]
    for i,w in enumerate(a):
        op,rs=w>>26,w>>21&31
        if rs==29 and op in(9,0x23,0x24,0x28,0x29,0x2b,0x31,0x39) and i not in(0,134):
            old=w&65535;new=related_offset(i,old);out[i]=(w&0xffff0000)|new;sites.append((i,old,new))
    return tuple(out),refs,sites
def main():
    dest=O/'normalization-v18.json';assert not dest.exists() and not GUARDS.exists()
    data,refs=payload(RAW,FN);truth,tr=payload(ORIGINAL,FN);a=struct.unpack('>137I',data);b=struct.unpack('>137I',truth)
    out,rr,sites=transfer(a,refs);assert out==b and rr==tr
    # Complete changes preserve opcode, source/value register and SP base; only homes change.
    changed=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y];assert len(changed)==64
    assert all((a[i]^b[i])&0xffff0000==0 and a[i]>>21&31==29 for i in changed)
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())));out=io.StringIO(newline='');w=csv.DictWriter(out,fieldnames=fields,lineterminator='\r\n' if head.endswith(b'\r\n') else '\n')
    for i in changed:w.writerow(dict(filename=OWNER,function=FN,offset=hex(i*4),expected=hex(a[i]),replacement=hex(b[i]),expected_relocations=spec(refs.get(i*4,[])),replacement_relocations=spec(tr.get(i*4,[])),note='Normalize ray constructor packet homes and equal-value store order',insert_after='',insert_after_relocations='',omit='false'))
    (O/'guard-suffix-v18.csv').write_bytes(out.getvalue().encode());GUARDS.write_bytes(head+out.getvalue().encode())
    normalized=assemble(emit(RAW,GUARDS),'normalized-v18')
    template=assemble(pg.emit_padded_assembly(O/'baseline-v2-owner.o',B/'conker/asm/11C2B0.s',function_objects={FN:ORIGINAL},word_patches_path=B/'conker/retail_word_patches.us.csv',filename=OWNER),'original-substitution-v18')
    assert normalized.read_bytes()==template.read_bytes()
    generic=assemble(pc.emit_padded_assembly(RAW,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=GUARDS),'generic-route-v18')
    assert payload(normalized,FN)==payload(generic,FN)==payload(ORIGINAL,FN)
    before=B/('conker/build/'+SOURCE+'.o');fixed=same_functions(before,normalized,excluded=(FN,));assert fixed==43 and normalized_pools(before)==normalized_pools(normalized)==normalized_pools(generic)
    result=dict(passed=True,raw_words=137,retail_words=137,raw_frame=248,retail_frame=248,direct_words=73,guard_rows=64,changed_indices=changed,stack_sites=sites,
        independent_original_substitution_equals_actual_route_owner=True,generic_and_generated_routes_literal_root=True,other_padded_functions_fixed=fixed,
        pools_fixed=True,prior_owner_guards=209,prior_guard_prefix_unchanged=GUARDS.read_bytes().startswith(head),insertions=0,omissions=0,
        source_parameters_extent=108,defined_parameters_prefix=90,descriptor_extent=88,owner_snapshot_in_unused_source_tail=True,owner_link_overwrites_copied_tail=True,
        guest_native_and_lifetime_relation_pending=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='stack_sites'}),flush=True)
if __name__=='__main__':main()
