"""Two typed translation units and exact full-state MIPS vectors at O0/O2/O3."""
from tools.tests.game_script_query_1509e3dc_match_model import *
from tools.tests.game_script_query_1509e3dc_match_callers import Caller,extras
from tools.tests.game_script_query_1509e3dc_match_sdk import preamble,definition,caller_body,native_command,ROOT_TYPES
import re
NAMES=list(PROVIDERS);KINDS={name:i+1 for i,name in enumerate(NAMES)}
def native_cases():
    for c in cases():yield c,None
    for command,p,count,outcome in itertools.product(tuple(range(22))+(-1,22,0x80000000),range(2),(0,1,4,8),range(2)):
        yield Case(command,p,p&1,outcome,255,0,p,(0xabc+p*173)&4095),count
class NativeCaller(Caller):
    def execute(self,w):
        super().execute(w)
        if w==0x27bd0018:self.root_exit_wire=wire(self.memory)
def delta(base,value):
    out=bytearray();i=0
    while i<len(value):
        if value[i]==base[i]:i+=1;continue
        start=i;data=[]
        while i<len(value)and value[i]!=base[i]and len(data)<255:data.append(value[i]);i+=1
        out.extend(struct.pack('>HB',start,len(data)));out.extend(data)
    return bytes(out)+b'\xff\xff'
def vectors():
    bases=[wire(fixture(Case(identity=0,selector=0,seed=s)))for s in range(4)];packed=[];ids={};rows=[];rootcases=callercases=0
    def pack(value,seed):
        item=(seed,delta(bases[seed],value))
        if item not in ids:ids[item]=len(packed);packed.append(item)
        return ids[item]
    for c,count in native_cases():
        if count is None:
            initial=fixture(c);m=Machine(original_words(),c,memory=initial);entry=wire(initial);m.run();exitwire=wire(m.memory);extra=[0]*8;rootcases+=1
        else:
            m=NativeCaller(original_words(),c,count);initial=m.initial_caller_memory;m.run();entry=m.root_entries[0][1];exitwire=m.root_exit_wire;extra=extras(c);callercases+=1
        assert preserved(m)and len(m.calls)<=1
        callrows=[]
        for (target,a),before,after in zip(m.calls,m.boundary_wires,m.after_wires):
            name=next(n for n in NAMES if SYMBOLS[n]==target);values=list(a)+[0]*(2-len(a));callrows.append('{%d,%d,{%s},%d,%d}'%(KINDS[name],len(a),','.join('0x%08Xu'%v for v in values),pack(before,c.seed),pack(after,c.seed)))
        call='{'+','.join(callrows or['{0,0,{0,0},0,0}'])+'}'
        rows.append('{0x%08Xu,0x%08Xu,%d,%d,%d,%d,%d,%d,{%s},%d,%d,%d,%d,0x%08Xu,%d,%s}'%(U(c.selector),U(c.command),c.pattern,c.mutation,c.outcome,c.identity,int(count is not None),count or 0,','.join('0x%08Xu'%U(v)for v in extra),pack(wire(initial),c.seed),pack(entry,c.seed),pack(exitwire,c.seed),pack(wire(m.memory),c.seed),m.r[2],len(m.calls),call))
    parts=['static const u8 base_wires[4][WIRE]={'+',\n'.join('{'+','.join(map(str,b))+'}'for b in bases)+'};']
    parts+=['static const u8 delta_%d[]={%s};'%(i,','.join(map(str,d)))for i,(_,d)in enumerate(packed)]
    parts+=['static const struct Packed packed[]={'+','.join('{%d,delta_%d}'%(b,i)for i,(b,_)in enumerate(packed))+'};','static const struct Case cases[]={\n'+',\n'.join(rows)+'\n};']
    return '\n'.join(parts),dict(cases=len(rows),direct_root_cases=rootcases,complete_caller_cases=callercases,base_wires=4,exact_delta_blobs=len(packed),public_bytes=979)
def runtime_source():
    template=(O/'native_runtime_v39.c.in').read_text();decls='s32 selected_impl(s32,s32,s32*);\ns32 selected(s32,s32,s32*);\ns32 selected_caller(s32,...);\n'
    constants='static const u32 float_returns[8]={'+','.join('0x%08Xu'%bits(f)for f in FLOAT_RETURNS)+'};\nstatic const u32 coordinates[8][3]={'+','.join('{'+','.join('0x%08Xu'%bits(f)for f in row)+'}'for row in COORDS)+'};\nstatic const u32 provider_addresses[15]={0,'+','.join('0x%08Xu'%SYMBOLS[n]for n in NAMES)+'};'
    providers=[]
    for name,(result,types)in PROVIDERS.items():
        args=','.join(t+' a'+str(i)for i,t in enumerate(types))or'void';vals=['(u32)a'+str(i)for i in range(len(types))]+['0']*(2-len(types));call='provider(%d,%d,%s,%s);'%(KINDS[name],len(types),*vals)
        answer='from_bits(float_returns[current->pattern])'if result=='f32'else'current->outcome?&actor:0'if result=='struct127 *'else'('+result+')integer_returns[current->pattern]'
        providers.append('__attribute__((noinline,noclone)) '+result+' '+name+'('+args+'){'+call+'return '+answer+';}')
    return template.replace('VECTORS','#include "native-v39-vectors.inc"').replace('SELECTED_DECLS',decls).replace('FLOAT_BITS',constants).replace('PROVIDERS','\n'.join(providers))
def main():
    dest=O/'native-v39.json';assert not dest.exists()
    for n in('owner-sdk-v17','actor-extent-v24','guest-v35','callers-v36','literal-v37','objects-v22'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    text=(O/'candidate-v13.c').read_text();head=preamble(text);assert hashlib.sha256(head.encode()).hexdigest()==json.loads((O/'owner-sdk-v17.json').read_bytes())['prefix_SHA256']
    contents,meta=vectors();inc=O/'native-v39-vectors.inc';assert not inc.exists();inc.write_text(contents);print(json.dumps(dict(stage='vectors',SHA256=sha(inc),**meta)),flush=True)
    root=definition(text,FN);parent=caller_body();runtime=runtime_source()
    def flags(opt,lto):return native_command(opt)+['-fno-builtin','-fstrict-aliasing','-fno-tree-loop-distribute-patterns','-Wno-unused-local-typedefs','-Werror=lto-type-mismatch']+(['-flto']if lto else[])
    def rt(label,opt,lto):
        p=O/('native-v39-runtime-'+label+'.c');obj=p.with_suffix('.o');p.write_text(head+'\n'+runtime);q=subprocess.run(flags(opt,lto)+['-c','-o',str(obj),str(p)],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-6000:];return obj
    def run(label,body,caller,opt,lto,obj):
        p=O/('native-v39-'+label+'.c');exe=p.with_suffix('.bin');assert not p.exists();body=body.replace('s32 '+FN+'(','__attribute__((noinline,noclone))\ns32 selected_impl(',1);caller=caller.replace('s32 func_1509BE40(','__attribute__((noinline,noclone))\ns32 selected_caller(',1)
        p.write_text(head+'\n#include <stdarg.h>\nextern s32 D_800D2F60[];\nextern s32 (*D_80088498[])(s32,s32,s32*);\n'+body+'\n'+caller+'\n')
        q=subprocess.run(flags(opt,lto)+['-o',str(exe),str(p),str(obj)],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-6000:];q=subprocess.run([str(exe)],capture_output=True,timeout=60);assert not(q.stdout or q.stderr);return q.returncode
    profiles=[]
    for opt in('-O0','-O2','-O3'):
        lto=opt!='-O0';code=run(opt[1:],root,parent,opt,lto,rt(opt[1:],opt,lto));assert code==0,(opt,code);profiles.append(dict(profile=opt,LTO=lto,cases=meta['cases'],exit=code));print(json.dumps(profiles[-1]),flush=True)
    obj=rt('controls','-O2',False);controls={
        'angle_result':('return (s32)func_150CF040(args[2], args[3]);','return (s32)func_150CF040(args[2], args[3]) + 1;'),
        'distance_delta':('(u32)args[2] - (u32)args[4]','(u32)args[2] + (u32)args[4]'),
        'distance_sum':('dx * dx + dz * dz','dx * dx - dz * dz'),
        'signed_global':('return D_800E0BD0;','return (u8)D_800E0BD0;'),
        'flag_mask':('D_8008FDBC & 0x40','D_8008FDBC & 0x80'),
        'signed_byte_index':('D_800E0BE0[args[2]]','D_800E0BE0[args[2] ^ 1]'),
        'channel_scale':('65536.0f','32768.0f'),
        'numeric_actor_ID':('(u8)args[2]','(u16)args[2]'),
        'packed_x':('((u32)x << 16)','((u32)x << 15)'),
        'packed_z':('((u32)z & 0xFFFF)','((u32)z & 0xFF)'),
        'signed_y':('return (s16)(s32)actor->y_position;','return (u16)(s32)actor->y_position;'),
        'null_actor_gate':('actor != NULL','actor == NULL'),
        'default_zero':('    return 0;\n}','    return 1;\n}')}
    killed=[]
    for name,(old,new)in controls.items():
        assert old in root,name;code=run('bad-'+name,root.replace(old,new),parent,'-O2',False,obj);assert code!=0,(name,'ineffective control');killed.append(dict(name=name,exit=code));print(json.dumps(killed[-1]),flush=True)
    for name,old,new in(('caller_selector','flags &= 0xfff;','flags &= 0x7ff;'),('caller_restore','D_800D3840 = previous;','D_800D3840 = previous + 1;'),('caller_class','D_80088498[type]','D_80088498[type - 1]')):
        assert old in parent;code=run('bad-'+name,root,parent.replace(old,new),'-O2',False,obj);assert code!=0,(name,'ineffective caller control');killed.append(dict(name=name,exit=code));print(json.dumps(killed[-1]),flush=True)
    row=dict(passed=True,vector_metadata=meta,profiles=profiles,two_translation_units=True,actual_root_and_complete_variadic_caller_C_bodies=True,typed_three_lane_root_observer_and14_noinline_providers=True,complete979_byte_wires_at_root_entry_exit_before_after_every_provider_and_final_return=True,complete812_byte_actor_and96_byte_argument_window=True,exact_base_plus_delta_expansion_no_hashes_or_retained_byte_masks=True,strict_aliasing_UBSan_traps_O2_O3_LTO_and_fatal_type_mismatch=True,effective_C_and_caller_controls=killed,vector_SHA256=sha(inc),source_SHA256=sha(O/'candidate-v13.c'),FCSR_hardware_and_deep_providers_not_claimed=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
