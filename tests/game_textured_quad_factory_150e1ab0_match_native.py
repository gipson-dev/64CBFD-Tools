"""SDK32 semantic C, two actual callers, every public byte and every typed lane."""
from tools.tests.game_textured_quad_factory_150e1ab0_match_callers import *
from tools.tests.game_textured_quad_factory_150e1ab0_match_sdk import preamble,native_command,definition,ROOT_TYPES,WRAP0_TYPES,WRAP1_TYPES

def canonical_args(values):
    out=[]
    for v,kind in zip(values,ROOT_TYPES):
        if kind=='s8':v=U(((v&255)^128)-128)
        elif kind=='s16':v=U(half(v))
        elif kind=='u8':v&=255
        elif kind=='u16':v&=65535
        out.append(U(v))
    assert len(out)==28;return out

def vectors():
    blobs={};rows=[]
    def label(blob):
        if blob not in blobs:blobs[blob]='wire_%d'%len(blobs)
        return blobs[blob]
    entries=[(0,c)for c in corpus(native=True)if c.phase==0]+[(kind+1,c)for kind in(0,1)for c in parent_cases()]
    for kind,c in entries:
        initial=fixture(c);m=Machine(original_words(),c,memory=initial)if kind==0 else Caller(original_words(),c,kind-1);m.run();assert preserved(m)and len(m.root_entries)==1 and m.root_entries[0][1]==wire(initial)
        args=root_args(c)if kind==0 else parent_args(kind-1,c);args=tuple(args)+(0,)*(28-len(args));root=canonical_args(m.root_entries[0][0]);calls=[]
        for(target,actual),before,after in zip(m.calls,m.boundary_wires,m.after_wires):
            which={ALLOC:1,ANGLE:2,FREE:3}[target];a=actual+(0,)*(6-len(actual));calls.append('{%d,{%s},%s,%s}'%(which,','.join('0x%08XUL'%v for v in a),label(before),label(after)))
        rows.append('{%d,{%s},%d,%d,%d,%s,%s,{%s},%d,{%s}}'%(kind,','.join('0x%08XUL'%v for v in args),c.outcome,c.mutation,c.seed,label(wire(initial)),label(wire(m.memory)),','.join('0x%08XUL'%v for v in root),len(calls),','.join(calls)))
    output='\n'.join('static const u8 %s[WIRE]={%s};'%(name,','.join(map(str,blob)))for blob,name in blobs.items())+'\nstatic const struct Case cases[]={\n'+',\n'.join(rows)+'\n};\n';return output,len(entries),len(blobs)

def formals(types):return ','.join(t+' a'+str(i)for i,t in enumerate(types))
def actuals(types):
    out=[]
    for i,kind in enumerate(types):out.append('real(v[%d])'%i if kind=='f32'else'(void*)resolve(v[%d])'%i if kind=='void *'else'('+kind+')v[%d]'%i)
    return ','.join(out)

def glue():
    names=','.join('a'+str(i)for i in range(28));assign=[]
    for i,kind in enumerate(ROOT_TYPES):assign.append('a[%d]='%i+('floatBits(a%d)'%i if kind=='f32'else'pointerToken((u32)a%d)'%i if kind=='void *'else'(u32)(s32)a%d'%i)+';')
    log='void __attribute__((noinline,noclone)) func_150E1AB0('+formals(ROOT_TYPES)+'){u32 a[28],i;'+''.join(assign)+'rootCalls++;for(i=0;i<28;i++)if(a[i]!=active->root[i])error=42;checkWire(active->initial);selected('+names+');}\n'
    invoke='static __attribute__((noinline,noclone))void invoke(void){const u32*v=active->args;if(active->path==0)func_150E1AB0('+actuals(ROOT_TYPES)+');else if(active->path==1)func_150E2DB4('+actuals(WRAP0_TYPES)+');else func_150E2EA4('+actuals(WRAP1_TYPES)+');}\n'
    return log,invoke

RUNTIME=r"""
enum{WIRE=600};
static QuadFactoryRecordE1AB0 output[2];static QuadTextureE1AB0 textures[2];static u8 owner[32];static u32 marker[4];
QuadTextureE1AB0 *D_8008CA4C[256];
struct Invocation{u32 kind,args[6];const u8*before,*after;};
struct Case{u32 path,args[28],outcome,mutation,seed;const u8*initial,*final;u32 root[28],count;struct Invocation call[4];};
#include "native-v24-vectors.inc"
static const struct Case*active;static u32 error,calls,rootCalls,angles;static QuadFactoryRecordE1AB0 *current;
static void copyBytes(u8*d,const u8*s,u32 n){u32 i;for(i=0;i<n;i++)d[i]=s[i];}
static u32 equal(const u8*a,const u8*b,u32 n){u32 i;for(i=0;i<n;i++)if(a[i]!=b[i])return 0;return 1;}
static u32 readBig(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static u32 littleWord(const u8*p){return p[0]|((u32)p[1]<<8)|((u32)p[2]<<16)|((u32)p[3]<<24);}
static void bigWord(u8*p,u32 v){p[0]=v>>24;p[1]=v>>16;p[2]=v>>8;p[3]=v;}
static void littleStore(u8*p,u32 v){p[0]=v;p[1]=v>>8;p[2]=v>>16;p[3]=v>>24;}
static void flip(u8*p,u32 n){u32 i;u8 t;for(i=0;i<n/2;i++){t=p[i];p[i]=p[n-1-i];p[n-1-i]=t;}}
static f32 real(u32 x){union{u32 bits;f32 value;}v;v.bits=x;return v.value;}
static u32 floatBits(f32 x){union{u32 bits;f32 value;}v;v.value=x;return v.bits;}
static u32 pointerToken(u32 x){u32 i,a;for(i=0;i<2;i++){a=(u32)&output[i];if(x>=a&&x<a+256)return(i?0x51000:0x50000)+x-a;a=(u32)&textures[i];if(x>=a&&x<a+10)return(i?0x61000:0x60000)+x-a;}a=(u32)owner;if(x>=a&&x<a+32)return 0x70000+x-a;return x;}
static u32 resolve(u32 x){if(x>=0x50000&&x<0x50100)return(u32)&output[0]+x-0x50000;if(x>=0x51000&&x<0x51100)return(u32)&output[1]+x-0x51000;if(x>=0x60000&&x<0x6000a)return(u32)&textures[0]+x-0x60000;if(x>=0x61000&&x<0x6100a)return(u32)&textures[1]+x-0x61000;if(x>=0x70000&&x<0x70020)return(u32)owner+x-0x70000;return x;}
static void recordScalars(u8*p){u32 i,j;static const u32 shorts[]={0x90,0xd2,0xd4,0xd6,0xd8,0xe0};for(i=0;i<8;i++)for(j=0;j<6;j++)flip(p+16+16*i+2*j,2);for(i=0;i<6;i++)flip(p+shorts[i],2);for(i=0x94;i<=0xcc;i+=4)flip(p+i,4);for(i=0xe4;i<=0xf8;i+=4)flip(p+i,4);}
static const u32 indices[]={0,1,35,39,255};
static void snapshot(u8*w){u32 i,j;for(i=0;i<2;i++){u8*p=w+256*i;copyBytes(p,(const u8*)&output[i],256);recordScalars(p);bigWord(p+0xdc,pointerToken(littleWord((const u8*)&output[i]+0xdc)));}for(i=0;i<2;i++){u8*p=w+512+10*i;copyBytes(p,(const u8*)&textures[i],10);flip(p+6,2);flip(p+8,2);}copyBytes(w+532,owner,32);for(i=0;i<4;i++)bigWord(w+564+4*i,marker[i]);for(j=0;j<5;j++)bigWord(w+580+4*j,pointerToken((u32)D_8008CA4C[indices[j]]));}
static __attribute__((noinline))void checkWire(const u8*expected){u8 w[WIRE];snapshot(w);if(!equal(w,expected,WIRE))error=32;}
static const struct Invocation*begin(u32 kind,const u32*a){u32 i;const struct Invocation*v;if(calls>=active->count){error=40;return 0;}v=&active->call[calls++];if(v->kind!=kind)error=41;for(i=0;i<6;i++)if(a[i]!=v->args[i])error=42;checkWire(v->before);return v;}
static void finish(const struct Invocation*v){if(v)checkWire(v->after);}
static u32 textureIndex(void){return(u16)active->root[12];}
void*__attribute__((noinline,noclone))func_15167A68(s32 kind,s32 subtype,s32 bytes,s32 flags,u8 priority,u8 context){u32 a[6]={(u32)kind,(u32)subtype,(u32)bytes,(u32)flags,priority,context};const struct Invocation*v=begin(1,a);if(!v)return 0;current=active->outcome?&output[active->outcome-1]:0;if(current){current->header[1]=0;current->header[12]=255;}if(active->mutation&1){D_8008CA4C[textureIndex()]=&textures[1];textures[1].width+=7;owner[3]^=0x5a;}marker[0]=1;finish(v);return current;}
f32 __attribute__((noinline,noclone))func_150484A0(f32 x,f32 y){u32 a[6]={floatBits(x),floatBits(y),0,0,0,0},answer;const struct Invocation*v=begin(2,a);if(!v)return 0;angles++;if(angles==1){if(active->mutation&2){current->x=real(0x3f400000);textures[0].height^=0x2222;}}else if(angles==2){if(active->mutation&4){current->y=real(0xc0a00000);current->countD4=0x6b2d;D_8008CA4C[textureIndex()]=&textures[0];}}else error=44;answer=(angles==1?0x3f000000:0xbf000000)+active->seed*0x4000;marker[1]=angles;marker[2]=answer;finish(v);return real(answer);}
void __attribute__((noinline,noclone))func_1516979C(struct102*p){u32 a[6]={pointerToken((u32)p),0,0,0,0,0};const struct Invocation*v=begin(3,a);if(!v)return;marker[3]=a[0];if(active->mutation&4)current->phaseDB=0x7b;finish(v);}
f32 __attribute__((noinline,noclone))sqrtf(f32 x){return __builtin_sqrtf(x);}
SELECTED_DECL
ROOT_DECL
ROOT_LOG
ACTUAL_PARENTS
INVOKE
static s32 run(void){u32 i,j,k;typedef char pin_record[(sizeof(output[0])==256)?1:-1];typedef char pin_texture[(sizeof(textures[0])==10)?1:-1];typedef char pin_word[(sizeof(void*)==4)?1:-1];typedef char pin_endian[(__BYTE_ORDER__==__ORDER_LITTLE_ENDIAN__)?1:-1];
 for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){active=&cases[i];error=calls=rootCalls=angles=0;current=0;for(j=0;j<2;j++){u8*p=(u8*)&output[j];copyBytes(p,active->initial+256*j,256);recordScalars(p);littleStore(p+0xdc,resolve(readBig(active->initial+256*j+0xdc)));copyBytes((u8*)&textures[j],active->initial+512+10*j,10);flip((u8*)&textures[j]+6,2);flip((u8*)&textures[j]+8,2);}copyBytes(owner,active->initial+532,32);for(j=0;j<4;j++)marker[j]=readBig(active->initial+564+4*j);for(k=0;k<5;k++)D_8008CA4C[indices[k]]=(QuadTextureE1AB0*)resolve(readBig(active->initial+580+4*k));invoke();checkWire(active->final);if(error)return(s32)error;if(rootCalls!=1||calls!=active->count)return 46;}
 return 0;}
void __attribute__((force_align_arg_pointer))_start(void){u32 csr=0x1f80;s32 code;__asm__ volatile("ldmxcsr %0"::"m"(csr):"memory");code=run();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
"""

def main():
    dest=O/'native-v24.json';assert not dest.exists()
    for n in('owner-sdk-v17','guest-v18','callers-v20','objects-v21'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    text=(O/'candidate-v16.c').read_text();root=definition(text,FN);head=preamble(text);assert hashlib.sha256(head.encode()).hexdigest()==json.loads((O/'owner-sdk-v17.json').read_bytes())['prefix_SHA256']
    parent_text=(O/'selected-wrappers-v19.c').read_text();parents=[definition(parent_text,n)for n in PARENTS]
    contents,count,blobcount=vectors();include=O/'native-v24-vectors.inc';assert not include.exists();include.write_text(contents);assert count==640;print(json.dumps(dict(stage='native_vectors_ready',cases=count,direct=384,parents=[128,128],blobs=blobcount,bytes=include.stat().st_size)),flush=True)
    logger,invoke=glue();selected_decl='void selected('+','.join(ROOT_TYPES)+');';root_decl='void func_150E1AB0('+','.join(ROOT_TYPES)+');'
    def flags(opt):return native_command(opt)+['-fno-builtin','-fstrict-aliasing','-fno-tree-loop-distribute-patterns','-fsanitize=float-cast-overflow','-Wno-unused-local-typedefs','-Werror=lto-type-mismatch','-mfpmath=sse','-msse2','-fno-math-errno','-ffp-contract=off']+(['-flto']if opt!='-O0'else[])
    def runtime(label,opt,bodies):
        p=O/('native-v24-runtime-'+label+'.c');obj=p.with_suffix('.o');assert not p.exists();actual='\n'.join('__attribute__((noinline,noclone))\n'+s for s in bodies);code=RUNTIME.replace('SELECTED_DECL',selected_decl).replace('ROOT_DECL',root_decl).replace('ROOT_LOG',logger).replace('ACTUAL_PARENTS',actual).replace('INVOKE',invoke);p.write_text(head+'\n'+code)
        q=subprocess.run(flags(opt)+['-c','-o',str(obj),str(p)],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-4000:];return obj
    def run(label,body,opt,rt):
        p=O/('native-v24-'+label+'.c');exe=p.with_suffix('.bin');assert not p.exists();body=body.replace('void func_150E1AB0(','__attribute__((noinline,noclone))\nvoid selected(',1);p.write_text(head+'\n'+body+'\n');q=subprocess.run(flags(opt)+['-o',str(exe),str(p),str(rt)],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-4000:];q=subprocess.run([str(exe)],capture_output=True,timeout=45);assert not(q.stdout or q.stderr),(q.stdout+q.stderr)[-2000:];return q.returncode
    profiles=[];runtimes={}
    for opt in('-O0','-O2','-O3'):
        rt=runtime(opt[1:],opt,parents);runtimes[opt]=rt;code=run(opt[1:],root,opt,rt);assert code==0,(opt,code);profiles.append(dict(profile=opt,cases=count,exit=code));print(json.dumps(profiles[-1]),flush=True)
    controls={'wrong_disabled_count':('created->countE0 = -1;','created->countE0 = count14;'),'wrong_link_sign':('created->countD6 = -count15;','created->countD6 = count15;'),'wrong_width_edge':('->width - 1U','->width - 2U'),'short_quad_loop':('i != 2','i != 1'),'wrong_target_axis':('created->targetZ = targetZ;','created->targetZ = targetX;'),'wrong_yaw_sign':('func_150484A0(-dx, -dz)','func_150484A0(dx, -dz)'),'wrong_distance':('dx * dx + dz * dz','dx * dx + dx * dx'),'wrong_flag_lane':('created->flagFE = flag21;','created->flagFE = flag20;'),'cleared_retained_prefix':('created->lifetime = lifetime;','created->lifetime = lifetime;\n    created->header[2] = 0;')}
    killed=[]
    for name,(a,b)in controls.items():
        assert a in root,name;code=run('bad-'+name,root.replace(a,b),'-O2',runtimes['-O2']);assert code!=0,(name,'Ineffective C control');killed.append(dict(name=name,exit=code));print(json.dumps(killed[-1]),flush=True)
    changes=[('unused_first_lane',0,'func_150E1AB0(0,','func_150E1AB0(1,'),('wrong_forwarded_owner',0,', arg0, (u8) (s32) arg1',', NULL, (u8) (s32) arg1'),('second_flag_lane',1,'(u8) (s32) arg15','0U')];dispatches=[]
    for name,index,a,b in changes:
        bodies=list(parents);assert a in bodies[index],name;bodies[index]=bodies[index].replace(a,b,1);rt=runtime(name,'-O2',bodies);code=run('bad-'+name,root,'-O2',rt);assert code!=0,(name,'Ineffective caller control');dispatches.append(dict(name=name,exit=code));print(json.dumps(dispatches[-1]),flush=True)
    row=dict(passed=True,cases_per_profile=count,direct_cases_per_profile=384,actual_complete_C_parent_cases_per_profile=[128,128],profiles=profiles,actual_parent_words=[60,59],two_translation_units=True,actual_typed28_lane_entry_observer_and_noinline_ABI_boundaries=True,strict_aliasing_UBSan_float_cast_traps_and_O2_O3_LTO=True,fatal_LTO_type_mismatch=True,all600_public_bytes_helper_args_and_before_after_observations_checked=True,typed_scalar_endianness_pointer_tokens_and_formal_argument_promotions_canonicalized=True,all_retained_header_record_vertex_and_descriptor_bytes_unmasked=True,real_C_header_vertex_texture_and_owner_object_lifetimes=True,finite_input_floats_signed_zero_subnormal_and_overflow_to_infinity=True,round_to_nearest_SSE=True,native_NaN_payload_hardware_FCSR_and_deep_helpers_not_claimed=True,guest_only_incoming_home_and_negative_table_indices_excluded=True,vectors_from_original_MIPS=True,unique_wire_blobs=blobcount,effective_C_controls=killed,effective_parent_controls=dispatches,source_SHA256=sha(O/'candidate-v16.c'),vector_SHA256=sha(include),source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
