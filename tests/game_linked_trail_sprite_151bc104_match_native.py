"""Run SDK32 C and its actual callback against complete original-MIPS vectors."""
from tools.tests.game_linked_trail_sprite_151bc104_match_model import *
from tools.tests.game_linked_trail_sprite_151bc104_match_callers import Caller,parent_words
from tools.tests.game_linked_trail_sprite_151bc104_match_sdk import preamble,native_command,definition

def vectors():
    blobs={};rows=[]
    def label(blob):
        if blob not in blobs:blobs[blob]='wire_%d'%len(blobs)
        return blobs[blob]
    for c in corpus():
        if c.phase or c.mutation&16:continue
        for mode in(0,1):
            initial=fixture(c,uniform=True)
            m=Machine(original_words(),c,memory=initial)if mode==0 else Caller(parent_words(),original_words(),c,memory=initial)
            m.run();assert preserved(m);requests=iter(m.requests);headers=iter(m.headers);copies=iter(m.copy_packets);last=0;calls=[]
            for(target,args),before,after in zip(m.calls,m.boundary_wires,m.after_wires):
                a=list(args)+[0]*(15-len(args))
                if target in(FIRST,TRAIL):
                    last=1 if target==FIRST else 2;kind=last;a[0]=0xd000+last;t,packet=next(requests);assert t==target
                elif target==CHILD:last=3;kind=3;a[0]=0xd003;packet=next(headers)
                else:kind=4;a[1]=0xe000+last;packet=next(copies)
                calls.append('{%d,{%s},%d,{%s},%s,%s}'%(kind,','.join('0x%08XUL'%v for v in a),len(packet),','.join(map(str,packet)),label(before),label(after)))
            rows.append('{%d,0x%08XUL,0x%08XUL,%d,%d,%s,%s,%d,{%s}}'%(mode,PRIORITIES[c.seed%4],CONTEXTS[c.seed%4],c.outcome,c.mutation,label(wire(initial)),label(wire(m.memory)),len(calls),','.join(calls)))
    output='\n'.join('static const u8 %s[WIRE]={%s};'%(name,','.join(map(str,blob)))for blob,name in blobs.items())
    output+='\nstatic const struct Case cases[]={\n'+',\n'.join(rows)+'\n};\n';return output,len(rows),len(blobs)

RUNTIME=r'''
enum {WIRE=925};
struct NativeOwner {u8 prefix[0x14];f32 x,y,z;u8 middle[0x3b-0x20];u8 identity;u8 tail[0x80-0x3c];};
struct NativeOutput {u8 prefix[0x98];u8*payload;u8 tail[0x100-0x9c];};
union ChildStorage {struct225 alignment;u8 bytes[128];};
union MarkerStorage {u32 words[4];u8 bytes[16];};
static struct NativeOwner owner,otherOwner;static struct NativeOutput output[2];static u8 stateBytes[2][64];static union ChildStorage child;static union MarkerStorage marker;
s32 D_80082FA0;s8 D_8008FD8C;f32 D_800AA830,D_800DCA24;
struct Invocation {u32 kind,args[15],packetSize;u8 packet[36];const u8*before,*after;};
struct Case {u32 mode,priority,context,outcome,mutation;const u8*initial,*final;u32 count;struct Invocation call[6];};
#include "native-v38-vectors.inc"
static const struct Case*active;static u32 calls,error,lastFactory,copyCount,requestKind[2],metadata[2],stateCopied[2],firstIdentity,childAllocated,childIdentity,markerFlags;
static void copyBytes(u8*d,const u8*s,u32 n){u32 i;for(i=0;i<n;i++)d[i]=s[i];}
static u32 equal(const u8*a,const u8*b,u32 n){u32 i;for(i=0;i<n;i++)if(a[i]!=b[i])return 0;return 1;}
static void clearArgs(u32*a){u32 i;for(i=0;i<15;i++)a[i]=0;}
static u32 littleWord(const u8*p){return(u32)p[0]|((u32)p[1]<<8)|((u32)p[2]<<16)|((u32)p[3]<<24);}
static u32 readBig(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|(u32)p[3];}
static void bigWord(u8*p,u32 v){p[0]=v>>24;p[1]=v>>16;p[2]=v>>8;p[3]=v;}
static void flip(u8*p,u32 n){u32 i;u8 t;for(i=0;i<n/2;i++){t=p[i];p[i]=p[n-1-i];p[n-1-i]=t;}}
static f32 real(u32 bits){union{u32 bits;f32 value;}v;v.bits=bits;return v.value;}
static u32 pointerToken(u32 x){u32 a=(u32)&owner,b=(u32)&otherOwner;if(x>=a&&x<a+128)return 0x30000+x-a;if(x>=b&&x<b+128)return 0x31000+x-b;if(x==(u32)&output[0])return 0x50000;if(x==(u32)&output[1])return 0x54000;if(x==(u32)stateBytes[0])return 0x58000;if(x==(u32)stateBytes[1])return 0x59000;if(x==(u32)child.bytes)return 0x60000;return x;}
static u32 addressToken(const void*p){u32 x=(u32)p,i,a;for(i=0;i<2;i++){a=(u32)&output[i];if(x>=a&&x<a+256)return(i?0x54000:0x50000)+x-a;a=(u32)stateBytes[i];if(x>=a&&x<a+64)return(i?0x59000:0x58000)+x-a;}a=(u32)child.bytes;if(x>=a&&x<a+128)return 0x60000+x-a;error=30;return x;}
static void firstCodec(u8*p){u32 i;for(i=0;i<3;i++)bigWord(p+4*i,pointerToken(littleWord(p+4*i)));flip(p+12,4);flip(p+16,4);flip(p+20,2);}
static void trailCodec(u8*p){u32 i;for(i=0;i<3;i++)flip(p+4*i,4);flip(p+12,2);flip(p+14,2);flip(p+16,4);}
static void stateCodec(u8*p){u32 i;bigWord(p,pointerToken(littleWord(p)));for(i=8;i<36;i+=4)flip(p+i,4);}
static void identityCodec(u8*p){bigWord(p,pointerToken(littleWord(p)));}
static void snapshot(u8*w){u32 i;copyBytes(w,(const u8*)&owner,128);for(i=0x14;i<=0x1c;i+=4)flip(w+i,4);
 for(i=0;i<2;i++){u8*p=w+128+i*256;copyBytes(p,(const u8*)&output[i],256);if(requestKind[i]==1)firstCodec(p+16);else if(requestKind[i]==2)trailCodec(p+16);if(metadata[i])bigWord(p+0x98,pointerToken((u32)output[i].payload));}
 if(firstIdentity)identityCodec(w+128+0x40);
 for(i=0;i<2;i++){u8*p=w+640+i*64;copyBytes(p,stateBytes[i],64);if(stateCopied[i])stateCodec(p);}
 copyBytes(w+768,child.bytes,128);if(childAllocated)flip(w+768+2,2);if(childIdentity)identityCodec(w+768+0x28);
 copyBytes(w+896,marker.bytes,16);for(i=0;i<4;i++)if(markerFlags&(1U<<i))flip(w+896+4*i,4);
 copyBytes(w+912,(const u8*)&D_80082FA0,4);flip(w+912,4);w[916]=(u8)D_8008FD8C;copyBytes(w+917,(const u8*)&D_800AA830,4);flip(w+917,4);copyBytes(w+921,(const u8*)&D_800DCA24,4);flip(w+921,4);
}
static __attribute__((noinline)) void checkWire(const u8*expected){u8 observed[WIRE];snapshot(observed);if(!equal(observed,expected,WIRE))error=32;}
static const struct Invocation*begin(u32 kind,const u32*a,const u8*packet,u32 n){const struct Invocation*v;u32 i;if(calls>=active->count){error=40;return 0;}v=&active->call[calls++];if(v->kind!=kind||v->packetSize!=n)error=41;for(i=0;i<15;i++)if(v->args[i]!=a[i])error=42;if(!equal(v->packet,packet,n))error=43;checkWire(v->before);return v;}
static void finish(const struct Invocation*v){if(v)checkWire(v->after);}
void*__attribute__((noinline))func_15134908(void*opaque,s32 extra,u8 priority,s32 context){LinkedPositionRequest151BC104*d=opaque;u8 packet[28];u32 a[15];const struct Invocation*v;lastFactory=1;clearArgs(a);a[0]=0xd001;a[1]=(u32)extra;a[2]=priority;a[3]=(u32)context;copyBytes(packet,(const u8*)d,28);firstCodec(packet);v=begin(1,a,packet,28);if(!v)return 0;
 if(active->outcome&1){d->field16|=2;copyBytes((u8*)&output[0]+16,(const u8*)d,28);requestKind[0]=1;}
 if(active->mutation&1){d->field19^=0x55;owner.identity^=0x55;owner.x=-2.0f;owner.y=3.5f;owner.z=0.75f;D_80082FA0=0x7fffffff;D_8008FD8C=127;}
 marker.words[0]=1;markerFlags|=1;finish(v);return(active->outcome&1)?(void*)&output[0]:0;
}
u8*__attribute__((noinline))func_15147A80(void*opaque,s32 payloadBytes,s32 entryBytes,s32 activeCount,s32 first,s32 second,s32 resourceBytes,s32 value,void*optional,u8 priority,s32 context){TrailRequest151BC104*d=opaque;u8 packet[28];u32 a[15],index=(active->mutation&2)?0:1,payload=(active->mutation&2)?1:0;const struct Invocation*v;lastFactory=2;clearArgs(a);a[0]=0xd002;a[1]=(u32)payloadBytes;a[2]=(u32)entryBytes;a[3]=(u32)activeCount;a[4]=(u32)first;a[5]=(u32)second;a[6]=(u32)resourceBytes;a[7]=(u32)value;a[8]=(u32)optional;a[9]=priority;a[10]=(u32)context;copyBytes(packet,(const u8*)d,28);trailCodec(packet);v=begin(2,a,packet,28);if(!v)return 0;
 if(active->outcome&2){copyBytes((u8*)&output[index]+16,(const u8*)d,28);requestKind[index]=2;output[index].payload=stateBytes[payload];metadata[index]=1;}
 if(active->mutation&2){((u8*)d)[0]^=0x80;owner.identity^=0x33;owner.x=0.25f;}
 marker.words[1]=1;markerFlags|=2;finish(v);return(active->outcome&2)?(u8*)&output[index]:0;
}
struct225*__attribute__((noinline))func_15163414(Header*h,f32*x,f32*y,f32*z,s8 kind,u8 value,u8 a6,u8 a7,u8 a8,u8 a9,u8 aA,u8 aB,s32 extra,u8 priority,s32 context){u8 packet[6];u32 a[15];const struct Invocation*v;lastFactory=3;clearArgs(a);a[0]=0xd003;a[1]=pointerToken((u32)x);a[2]=pointerToken((u32)y);a[3]=pointerToken((u32)z);a[4]=(u32)(s32)kind;a[5]=value;a[6]=a6;a[7]=a7;a[8]=a8;a[9]=a9;a[10]=aA;a[11]=aB;a[12]=(u32)extra;a[13]=priority;a[14]=(u32)context;copyBytes(packet,(const u8*)h,6);flip(packet+2,2);v=begin(3,a,packet,6);if(!v)return 0;
 if(active->outcome&4){copyBytes(child.bytes,(const u8*)h,6);childAllocated=1;}if(active->mutation&4){h->unk4^=0x11;owner.identity^=0x0f;}marker.words[2]=1;markerFlags|=4;finish(v);return(active->outcome&4)?(struct225*)(void*)child.bytes:0;
}
void*__attribute__((noinline))memcpy(void*d,const void*s,size_t n){u8 packet[36];u32 a[15],token;const struct Invocation*v;if(n!=8&&n!=36){error=44;return d;}clearArgs(a);token=addressToken(d);a[0]=token;a[1]=0xe000+lastFactory;a[2]=n;copyBytes(packet,(const u8*)s,n);if(n==36)stateCodec(packet);else identityCodec(packet);v=begin(4,a,packet,n);if(!v)return d;
 copyBytes((u8*)d,(const u8*)s,n);if(n==36&&token==0x58000)stateCopied[0]=1;else if(n==36&&token==0x59000)stateCopied[1]=1;else if(n==8&&token==0x50040)firstIdentity=1;else if(n==8&&token==0x60028)childIdentity=1;else error=45;marker.words[3]=++copyCount;markerFlags|=8;finish(v);return d;
}
void func_151BC104(u8*,u8,s32);
ACTUAL_PARENT
static __attribute__((noinline,noclone))void dispatch(void){if(active->mode)func_1506A83C((s32)(u32)&owner,(s32)(u32)&otherOwner);else func_151BC104((u8*)&owner,(u8)active->priority,(s32)active->context);}
static __attribute__((noinline))void invoke(void){__asm__ volatile("subl $65536,%%esp\n\tmovl %%esp,%%edi\n\tmovl $16384,%%ecx\n\tmovl $0xa5a5a5a5,%%eax\n\tcld\n\trep stosl\n\taddl $65536,%%esp":::"eax","ecx","edi","memory","cc");dispatch();}
static s32 run(void){u32 i,j;typedef char pin_owner[(sizeof(owner)==128)?1:-1];typedef char pin_output[(sizeof(output[0])==256)?1:-1];typedef char pin_word[(sizeof(void*)==4&&sizeof(size_t)==4)?1:-1];typedef char pin_endian[(__BYTE_ORDER__==__ORDER_LITTLE_ENDIAN__)?1:-1];
 for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){active=&cases[i];calls=error=lastFactory=copyCount=firstIdentity=childAllocated=childIdentity=markerFlags=0;for(j=0;j<2;j++)requestKind[j]=metadata[j]=stateCopied[j]=0;copyBytes((u8*)&owner,active->initial,128);for(j=0x14;j<=0x1c;j+=4)flip((u8*)&owner+j,4);copyBytes((u8*)&otherOwner,(const u8*)&owner,128);otherOwner.identity^=0x40;
 copyBytes((u8*)&output[0],active->initial+128,256);copyBytes((u8*)&output[1],active->initial+384,256);copyBytes(stateBytes[0],active->initial+640,64);copyBytes(stateBytes[1],active->initial+704,64);copyBytes(child.bytes,active->initial+768,128);copyBytes(marker.bytes,active->initial+896,16);D_80082FA0=(s32)readBig(active->initial+912);D_8008FD8C=(s8)active->initial[916];D_800AA830=real(readBig(active->initial+917));D_800DCA24=real(readBig(active->initial+921));invoke();checkWire(active->final);if(error)return(s32)error;if(calls!=active->count)return 46;}
 return 0;
}
void __attribute__((force_align_arg_pointer))_start(void){s32 code=run();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
'''
def main():
    dest=O/'native-v38.json';assert not dest.exists()
    for n in('owner-sdk-v34','guest-v35','objects-v36','callers-v39'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    text=(O/'candidate-v32.c').read_text();root=definition(text,FN);head=preamble(text);parent=definition((O/'selected-caller-v21.c').read_text(),'func_1506A83C')
    assert hashlib.sha256(head.encode()).hexdigest()==json.loads((O/'owner-sdk-v34.json').read_bytes())['prefix_SHA256']
    contents,count,blobcount=vectors();include=O/'native-v38-vectors.inc';assert not include.exists();include.write_text(contents);print(json.dumps(dict(stage='native_vectors_ready',cases=count,blobs=blobcount,bytes=include.stat().st_size)),flush=True)
    def flags(opt):return native_command(opt)+['-fno-builtin','-fstrict-aliasing','-fno-tree-loop-distribute-patterns','-fsanitize=float-cast-overflow','-Wno-unused-local-typedefs','-Werror=lto-type-mismatch']+(['-flto']if opt!='-O0'else[])
    def runtime(label,opt,caller):
        p=O/('native-v38-runtime-'+label+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_text(head+'\n'+RUNTIME.replace('ACTUAL_PARENT','__attribute__((noinline,noclone))'+chr(10)+caller));q=subprocess.run(flags(opt)+['-c','-o',str(obj),str(p)],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-4500:];return obj
    def run(label,body,opt,rt):
        p=O/('native-v38-'+label+'.c');exe=p.with_suffix('.bin');assert not p.exists();p.write_text(head+'\n'+body+'\n');q=subprocess.run(flags(opt)+['-o',str(exe),str(p),str(rt)],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-4500:];q=subprocess.run([str(exe)],capture_output=True,timeout=45);assert not(q.stdout or q.stderr),(q.stdout+q.stderr)[-2000:];return q.returncode
    profiles=[];runtimes={}
    for opt in('-O0','-O2','-O3'):
        rt=runtime(opt[1:],opt,parent);runtimes[opt]=rt;code=run(opt[1:],root,opt,rt);assert code==0,(opt,code);profiles.append(dict(profile=opt,cases=count,exit=code));print(json.dumps(profiles[-1]),flush=True)
    controls={'unsigned_mode_gate':('D_8008FD8C < 5','(u8)D_8008FD8C < 5'),'wrong_count_boundary':('D_80082FA0 < 2','D_80082FA0 < 1'),'wrong_first_X_pointer':('linked.x = (f32 *)(owner + 0x14);','linked.x = (f32 *)(owner + 0x18);'),'short_trail_state_copy':('sizeof(trailState)','sizeof(trailState)-4'),'late_trail_position_reload':('        memcpy(*(u8 **)(created + 0x98),','        trailState.position.x = *(f32 *)(owner + 0x14);\n        memcpy(*(u8 **)(created + 0x98),'),'late_child_identity_reload':('        memcpy(created + 0x28,','        childOwner.identity = owner[0x3B];\n        memcpy(created + 0x28,'),'wrong_child_selector':('childHeader.unk1 = 14;','childHeader.unk1 = 13;'),'wrong_axis_order':('&childHeader, positionX, positionY, positionZ,','&childHeader, positionY, positionX, positionZ,'),'cleared_retained_header_byte':('childHeader.unk4 = 31;','childHeader.unk4 = 31;\n    childHeader.pad5 = 0;')}
    killed=[]
    for name,(a,b)in controls.items():
        assert a in root,name;code=run('bad-'+name,root.replace(a,b),'-O2',runtimes['-O2']);assert code!=0,(name,'Ineffective C control');killed.append(dict(name=name,exit=code));print(json.dumps(killed[-1]),flush=True)
    dispatches=[]
    for name,caller in(('wrong_forwarded_owner',parent.replace('(u8 *)(u32)arg0','(u8 *)(u32)arg1')),('double_dispatch',parent.replace('func_151BC104((u8 *)(u32)arg0, 0xFF, 1);','func_151BC104((u8 *)(u32)arg0, 0xFF, 1);\n    func_151BC104((u8 *)(u32)arg0, 0xFF, 1);'))):
        assert caller!=parent;rt=runtime(name,'-O2',caller);code=run('bad-'+name,root,'-O2',rt);assert code!=0,(name,'Ineffective parent control');dispatches.append(dict(name=name,exit=code));print(json.dumps(dispatches[-1]),flush=True)
    row=dict(passed=True,cases_per_profile=count,direct_cases_per_profile=count//2,actual_complete_C_parent_cases_per_profile=count//2,profiles=profiles,actual_parent_words=10,two_translation_units=True,strict_aliasing_UBSan_float_cast_traps_and_O2_O3_LTO=True,fatal_LTO_type_mismatch=True,entry_alignment_and_preserved_ABI_boundary_after_uniform_stack_prefill=True,all925_public_bytes_helper_args_packets_and_before_after_observations_checked=True,only_typed_scalar_endianness_and_actual_pointer_tokens_canonicalized=True,all_retained_bytes_unmasked=True,metadata_pointer_and_owner_floats_have_real_C_object_lifetimes=True,guest_only_incoming_home_mutations_excluded_from_native=True,vectors_from_original_MIPS=True,unique_wire_blobs=blobcount,effective_C_controls=killed,effective_parent_controls=dispatches,source_SHA256=sha(O/'candidate-v32.c'),vector_SHA256=sha(include),source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
