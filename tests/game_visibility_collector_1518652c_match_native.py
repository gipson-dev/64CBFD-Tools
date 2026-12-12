"""Two typed TUs, original-MIPS vectors and exact delta-decoded public snapshots."""
from tools.tests.game_visibility_collector_1518652c_match_model import *
import re
from tools.tests.game_visibility_collector_1518652c_match_sdk import preamble,definition,native_command,ROOT_TYPES
def native_cases():
    for p,n,f,k in itertools.product(range(8),(0,1,4,16),(0,1,128,255),range(2)):
        mutation=(p+n+f+4*k)&7;yield Case(p,n,f,mutation,0,(p+mutation)%4)
    for f in range(256):yield Case(5,1,f,0,0,f%4)
OFFSETS={};_at=0
for _p,_n in REGIONS:OFFSETS[_p]=_at;_at+=_n
def canonical(w,c):
    w=bytearray(w);at=OFFSETS[LASTEND];p=int.from_bytes(w[at:at+4],'big');frame=STACK+c.phase-880+0x40
    if frame<=p<=frame+748:w[at:at+4]=struct.pack('>I',0xa0000000+p-frame)
    else:assert p==MARK,hex(p)
    return bytes(w)
def patch(base,w):
    out=bytearray();i=0
    while i<len(w):
        if base[i]==w[i]:i+=1;continue
        start=i;values=[]
        while i<len(w)and base[i]!=w[i]and len(values)<255:values.append(w[i]);i+=1
        out.extend(struct.pack('>HB',start,len(values)));out.extend(values)
    out.extend(b'\xff\xff');return bytes(out)
def vectors():
    bases=[];baseids={};packed=[];packids={};masks=[];maskids={};rows=[]
    def blob(w,baseid):
        delta=patch(bases[baseid],w);key=(baseid,delta)
        if key not in packids:packids[key]=len(packed);packed.append(key)
        return packids[key]
    def maskno(data):
        if data not in maskids:maskids[data]=len(masks);masks.append(data)
        return maskids[data]
    for c in native_cases():
        base=canonical(wire(fixture(replace(c,mode=0))),c)
        if base not in baseids:baseids[base]=len(bases);bases.append(base)
        baseid=baseids[base];initial=fixture(c);m=Machine(original_words(),c,memory=initial);m.run();assert preserved(m)
        initialid=blob(canonical(wire(initial),c),baseid);finalid=blob(canonical(wire(m.memory),c),baseid);calls=[]
        for(target,actual),before,after in zip(m.calls,m.boundary_wires,m.after_wires):
            kind={CONTEXT:1,COLLECT:2,ZERO:3,DRAW:4}[target];a=list(actual)
            if target==COLLECT:a[3]=0xb0000000
            elif target in(ZERO,DRAW):a[0]=0xa0000000
            a +=[0]*(4-len(a));calls.append('{%d,{%s},%d,%d}'%(kind,','.join('0x%08Xu'%v for v in a),blob(canonical(before,c),baseid),blob(canonical(after,c),baseid)))
        mask=maskno(m.mask_observations[0][0]if m.mask_observations else bytes(748));a=arguments(c)
        rows.append('{{%s},%d,%d,%d,%d,%d,%d,%d,0x%08Xu,%d,%d,{%s}}'%(','.join('0x%08Xu'%v for v in a),c.pattern,c.count,c.mode,c.mutation,c.seed,initialid,finalid,m.r[2],mask,len(calls),','.join(calls)))
    parts=['static const u8 base_wires[%d][WIRE]={'%len(bases)+',\n'.join('{'+','.join(map(str,b))+'}'for b in bases)+'};']
    parts+=['static const u8 delta_%d[]={%s};'%(i,','.join(map(str,d)))for i,(_,d)in enumerate(packed)]
    parts+=['static const struct Packed packed[]={' +','.join('{%d,delta_%d}'%(b,i)for i,(b,_)in enumerate(packed))+'};','static const u8 masks[%d][MASK_BYTES]={'%len(masks)+',\n'.join('{'+','.join(map(str,b))+'}'for b in masks)+'};','static const struct Case cases[]={\n'+',\n'.join(rows)+'\n};']
    return '\n'.join(parts),dict(cases=len(rows),base_wires=len(bases),exact_snapshot_delta_blobs=len(packed),complete_mask_blobs=len(masks))
def main():
    dest=O/'native-v34.json';assert not dest.exists()
    for n in('owner-sdk-v29','guest-v24','objects-v31'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    text=(O/'candidate-v28.c').read_text();head=preamble(text);assert hashlib.sha256(head.encode()).hexdigest()==json.loads((O/'owner-sdk-v29.json').read_bytes())['prefix_SHA256'];root=definition(text,FN)
    inc=O/'native-v33-vectors.inc';assert not inc.exists();contents,meta=vectors();inc.write_text(contents)
    assert meta==dict(cases=512,base_wires=32,exact_snapshot_delta_blobs=2368,complete_mask_blobs=44)
    assert sha(inc)==MANIFEST['native_vectors_SHA256']
    print(json.dumps(dict(stage='exact_original_MIPS_vectors_freshly_generated',SHA256=sha(inc),**meta)),flush=True)
    template=(O/'native_runtime_v34.c.in').read_text();decl='s32 selected('+','.join(ROOT_TYPES)+');';runtime_code=template.replace('VECTORS','#include "native-v33-vectors.inc"').replace('SELECTED_DECL',decl)
    def flags(opt,lto):return native_command(opt)+['-fno-builtin','-fstrict-aliasing','-fno-tree-loop-distribute-patterns','-Wno-unused-local-typedefs','-Werror=lto-type-mismatch']+(['-flto']if lto else[])
    def runtime(label,opt,lto):
        p=O/('native-v34-runtime-'+label+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_text(head+'\n'+runtime_code)
        q=subprocess.run(flags(opt,lto)+['-c','-o',str(obj),str(p)],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-5000:];return obj
    def run(label,body,opt,lto,rt):
        p=O/('native-v34-'+label+'.c');exe=p.with_suffix('.bin');assert not p.exists();body=body.replace('s32 '+FN+'(','__attribute__((noinline,noclone))\ns32 selected(',1);p.write_text(head+'\n'+body+'\n')
        q=subprocess.run(flags(opt,lto)+['-o',str(exe),str(p),str(rt)],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-5000:]
        q=subprocess.run([str(exe)],capture_output=True,timeout=45);assert not(q.stdout or q.stderr);return q.returncode
    profiles=[]
    for opt in('-O0','-O2','-O3'):
        lto=opt!='-O0';rt=runtime(opt[1:],opt,lto);code=run(opt[1:],root,opt,lto,rt);assert code==0,(opt,code);profiles.append(dict(profile=opt,cases=512,LTO=lto,exit=code));print(json.dumps(profiles[-1]),flush=True)
    rt=runtime('controls','-O2',False);controls={
      'empty_gate':('count == 0','count != 0'),
      'relative_index':('index += byte;','index = byte;'),
      'absolute_mask':('& 0x7FFF;','& 0xFFFF;'),
      'filter_predicate':('D_800D3668[index] == 1','D_800D3668[index] != 1'),
      'bit_position':('1u << (index & 31)','1u << ((index + 1) & 31)'),
      'maximum':('maximum < index','maximum > index'),
      'leaf_slot':('selected[count - 1]','selected[0]'),
      'upper_bound':('(u32)x + (u32)radius','(u32)x - (u32)radius'),
      'output_count':('return func_150A5B90(visible, out, transform, limit) - out;','return func_150A5B90(visible, out, transform, limit) - out + 1;'),
      'database_copy':('D_800D3690 = D_800DBE3C;','D_800D3690 = 0;'),
      'zero_length':('bzero(visible, sizeof(visible));','bzero(visible, sizeof(visible) - 4);'),
      'long_stride':('stream += 2;','stream++;')}
    killed=[]
    for name,(old,new)in controls.items():
        assert old in root,name;code=run('bad-'+name,root.replace(old,new),'-O2',False,rt);assert code!=0,(name,'Ineffective C control');killed.append(dict(name=name,exit=code));print(json.dumps(killed[-1]),flush=True)
    result=dict(passed=True,cases_per_profile=512,profiles=profiles,two_translation_units=True,typed_six_lane_root_observer_and_four_noinline_providers=True,strict_aliasing_UBSan_traps_and_O2_O3_LTO=True,fatal_LTO_type_mismatch=True,all11489_live_public_bytes_compared_before_after_each_provider_and_at_return=True,all748_private_mask_bytes_compared_while_alive=True,exact_delta_expansion_with_no_hash_or_retained_byte_mask=True,typed_big_endian_scalars_vertices_matrix_and_pointer_tokens=True,private_bitset_end_pointer_captured_during_last_provider_before_local_lifetime_ends=True,final_native_pointer_bytes_use_that_captured_value_without_reading_dangling_C_pointer=True,source_has_no_bitset_end_reassignment_after_final_provider=True,guest_full_RAM_after_return_includes_literal_retained_pointer=True,all256_flag_values_and_all16_leaf_slots=True,real_leaf_filter_output_matrix_and_marker_C_objects=True,deep_provider_rendering_hardware_and_gameplay_not_claimed=True,effective_C_negative_controls=killed,source_SHA256=sha(O/'candidate-v28.c'),vector_SHA256=sha(inc),vector_metadata=meta,typed_pointer_token_fixture_corrected=True,original_MIPS_vectors_freshly_regenerated=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
