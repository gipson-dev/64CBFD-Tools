"""Execute SDK32 C and the actual caller against original-MIPS byte vectors."""
from tools.tests.game_phase_effect_pair_15108850_match_model import *
from tools.tests.game_phase_effect_pair_15108850_match_sdk import preamble
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
from tools.tests.test_game_projected_packet_draw import native_command

def vectors():
    blobs={};rows=[]
    def label(blob):
        if blob not in blobs:blobs[blob]='wire_%d'%len(blobs)
        return blobs[blob]
    for c in corpus():
        if c.mutation&8:continue
        initial=fixture(c,uniform=True);m=Machine(original_words(),c,initial);m.run();assert preserved(m)
        invocations=[];factory=desc=header=copy=0
        for (target,args),before,after in zip(m.calls,m.boundary_wires,m.after_wires):
            arguments=list(args)+[0]*(5-len(args));prefix=0
            if target==FACTORY:
                kind=1;factory+=1;arguments[0]=0xd000+factory;packet=m.descriptors[desc];desc+=1
            elif target==CHILD:
                kind=2;arguments[0]=0xd003;packet,owner=m.headers[header];header+=1;prefix=int.from_bytes(owner,'big')
            else:
                kind=3;arguments[1]=0xe003 if args[2]==4 else 0xe000+factory;packet=m.copy_packets[copy];copy+=1
            invocations.append('{%d,{%s},%d,{%s},0x%08XUL,%s,%s}'%(kind,','.join('0x%08XUL'%v for v in arguments),len(packet),','.join(map(str,packet)),prefix,label(before),label(after)))
        rows.append('{0x%08XUL,%d,%d,%d,%s,%s,%d,{%s}}'%(SOURCE_WORDS[c.seed%4],c.outcome,c.mutation,BUFFER_BYTES[c.seed%4],label(wire(initial)),label(wire(m.memory)),len(invocations),','.join(invocations)))
    output='\n'.join('static const u8 %s[WIRE]={%s};'%(name,','.join(map(str,blob)))for blob,name in blobs.items())
    output+='\nstatic const struct Case cases[]={\n'+',\n'.join(rows)+'\n};\n';return output,len(rows),len(blobs)

RUNTIME=r'''
enum { WIRE=10344, OUTSIZE=5120 };
union OutputStorage {u32 words[OUTSIZE/4];u8 bytes[OUTSIZE];};
union ChildStorage {u32 words[24];u8 bytes[96];};
union MarkerStorage {u32 words[2];u8 bytes[8];};
static union OutputStorage output[2];static union ChildStorage childOutput;static union MarkerStorage marker;
struct Invocation {u32 kind,args[5],packetSize;u8 packet[60];u32 prefix;const u8*before,*after;};
struct Case {u32 sourceWord,outcome,mutation,bufferBytes;const u8*initial,*final;u32 count;struct Invocation call[6];};
#include "native-v16-vectors.inc"
static const struct Case*active;static u32 calls,error,factoryCount,allocated[2],stateCopied[2],stateOffset[2],childAllocated,linkCopied,mark0,mark1;
static void copyBytes(u8*d,const u8*s,u32 n){u32 i;for(i=0;i<n;i++)d[i]=s[i];}
static u32 equal(const u8*a,const u8*b,u32 n){u32 i;for(i=0;i<n;i++)if(a[i]!=b[i])return 0;return 1;}
static u32 littleWord(const u8*p){return(u32)p[0]|((u32)p[1]<<8)|((u32)p[2]<<16)|((u32)p[3]<<24);}
static void bigWord(u8*p,u32 v){p[0]=v>>24;p[1]=v>>16;p[2]=v>>8;p[3]=v;}
static void flip(u8*p,u32 n){u32 i;u8 t;for(i=0;i<n/2;i++){t=p[i];p[i]=p[n-1-i];p[n-1-i]=t;}}
static void descriptorCodec(u8*p){u32 i;static const u32 offsets[]={8,12,16,20,24,28,32,48,52};flip(p+4,2);for(i=0;i<9;i++)flip(p+offsets[i],4);}
static void stateCodec(u8*p){u32 i;static const u32 offsets[]={0,4,8,12,16,20,28};for(i=0;i<7;i++)flip(p+offsets[i],4);}
static u32 pointerToken(u32 word){if(word==(u32)output[0].bytes)return 0x50000;if(word==(u32)output[1].bytes)return 0x54000;if(word==(u32)childOutput.bytes)return 0x60000;return word;}
static u32 addressToken(const void*p){u32 x=(u32)p,a=(u32)output[0].bytes,b=(u32)output[1].bytes,c=(u32)childOutput.bytes;if(x>=a&&x<a+OUTSIZE)return 0x50000+x-a;if(x>=b&&x<b+OUTSIZE)return 0x54000+x-b;if(x>=c&&x<c+96)return 0x60000+x-c;error=30;return x;}
static void snapshot(u8*w){u32 i;for(i=0;i<2;i++){u8*p=w+i*OUTSIZE;copyBytes(p,output[i].bytes,OUTSIZE);if(allocated[i]){descriptorCodec(p+16);flip(p+0x50,4);}if(stateCopied[i])stateCodec(p+stateOffset[i]);}
 copyBytes(w+2*OUTSIZE,childOutput.bytes,96);if(childAllocated)flip(w+2*OUTSIZE+2,2);if(linkCopied)bigWord(w+2*OUTSIZE+0x18,pointerToken(littleWord(childOutput.bytes+0x18)));
 copyBytes(w+2*OUTSIZE+96,marker.bytes,8);if(mark0)flip(w+2*OUTSIZE+96,4);if(mark1)flip(w+2*OUTSIZE+100,4);
}
static __attribute__((noinline)) void checkWire(const u8*expected){u8 observed[WIRE];snapshot(observed);if(!equal(observed,expected,WIRE))error=32;}
static const struct Invocation*begin(u32 kind,const u32*a,const u8*packet,u32 n,u32 prefix){const struct Invocation*v;u32 i;if(calls>=active->count){error=40;return 0;}v=&active->call[calls++];if(v->kind!=kind||v->packetSize!=n||v->prefix!=prefix)error=41;for(i=0;i<5;i++)if(v->args[i]!=a[i])error=42;if(!equal(v->packet,packet,n))error=43;checkWire(v->before);return v;}
static void finish(const struct Invocation*v){if(v)checkWire(v->after);}
s32 __attribute__((noinline)) func_1513B5E0(EffectDescriptor1513BAE8*d,u8 mode,s32 extra,u8 priority,s32 context){u8 packet[60];u32 a[5],which,index,success;const struct Invocation*v;
 factoryCount++;which=factoryCount;a[0]=0xd000+which;a[1]=mode;a[2]=(u32)extra;a[3]=priority;a[4]=(u32)context;copyBytes(packet,(const u8*)d,60);descriptorCodec(packet);v=begin(1,a,packet,60,0);if(!v)return 0;
 index=(which==1||(active->mutation&4))?0:1;success=(active->outcome&(which==1?1:4))!=0;if(success){copyBytes(output[index].bytes+16,(const u8*)d,60);output[index].words[0x50/4]=active->bufferBytes;allocated[index]=1;}
 if(active->mutation&1)d->field0^=0x55;marker.words[0]=which;mark0=1;finish(v);return success?(s32)(u32)output[index].bytes:0;
}
struct225 *__attribute__((noinline)) func_1516037C(Header*h,struct226*owner,s32 size,u8 priority,s32 context){u8 packet[6];u32 a[5],prefix;const struct Invocation*v;PhaseEffectLink135D00*link=(PhaseEffectLink135D00*)((u8*)h-4);
 a[0]=0xd003;a[1]=(u32)owner;a[2]=(u32)size;a[3]=priority;a[4]=(u32)context;copyBytes(packet,(const u8*)h,6);flip(packet+2,2);prefix=pointerToken((u32)link->owner);v=begin(2,a,packet,6,prefix);if(!v)return 0;
 if(active->outcome&2){copyBytes(childOutput.bytes,(const u8*)h,6);childAllocated=1;}if(active->mutation&2){link->owner=output[1].bytes;h->unk4^=0x11;}marker.words[1]=(u32)owner;mark1=1;finish(v);return(active->outcome&2)?(struct225*)childOutput.bytes:0;
}
void *__attribute__((noinline)) memcpy(void*d,const void*s,size_t n){u8 packet[60];u32 a[5],token,index,offset;const struct Invocation*v;
 if(n!=4&&n!=36){error=44;return d;}token=addressToken(d);a[0]=token;a[1]=n==4?0xe003:0xe000+factoryCount;a[2]=n;a[3]=a[4]=0;copyBytes(packet,(const u8*)s,n);if(n==36)stateCodec(packet);else bigWord(packet,pointerToken(littleWord((const u8*)s)));v=begin(3,a,packet,n,0);if(!v)return d;
 copyBytes((u8*)d,(const u8*)s,n);if(n==4&&token==0x60018)linkCopied=1;else if(n==36&&token>=0x50000&&token<0x51400){index=0;offset=token-0x50000;stateCopied[index]=1;stateOffset[index]=offset;}else if(n==36&&token>=0x54000&&token<0x55400){index=1;offset=token-0x54000;stateCopied[index]=1;stateOffset[index]=offset;}else error=45;finish(v);return d;
}
void func_15108850(s32);
ACTUAL_PARENT
static __attribute__((noinline)) void invoke(u32 word){
 __asm__ volatile("subl $65536,%%esp\n\tmovl %%esp,%%edi\n\tmovl $16384,%%ecx\n\tmovl $0xa5a5a5a5,%%eax\n\tcld\n\trep stosl\n\taddl $65536,%%esp":::"eax","ecx","edi","memory");
 func_15009870((s32)word,(s32)0xcafe1234UL);
}
static s32 run(void){u32 i;
 typedef char pin_out[(sizeof(output[0])==OUTSIZE)?1:-1];typedef char pin_word[(sizeof(void*)==4&&sizeof(size_t)==4)?1:-1];typedef char pin_endian[(__BYTE_ORDER__==__ORDER_LITTLE_ENDIAN__)?1:-1];
 for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){active=&cases[i];calls=error=factoryCount=childAllocated=linkCopied=mark0=mark1=0;allocated[0]=allocated[1]=stateCopied[0]=stateCopied[1]=stateOffset[0]=stateOffset[1]=0;copyBytes(output[0].bytes,active->initial,OUTSIZE);copyBytes(output[1].bytes,active->initial+OUTSIZE,OUTSIZE);copyBytes(childOutput.bytes,active->initial+2*OUTSIZE,96);copyBytes(marker.bytes,active->initial+2*OUTSIZE+96,8);invoke(active->sourceWord);checkWire(active->final);if(error)return(s32)error;if(calls!=active->count)return 46;}
 return 0;
}
void __attribute__((force_align_arg_pointer)) _start(void){s32 code=run();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
'''

def main():
    dest=O/'native-v16.json';assert not dest.exists()
    for n in('owner-sdk-v11','guest-v13','objects-v14'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    source=(O/'candidate-v9.c').read_text();root=definition(source,FN);head=preamble(source);parent=definition((B/'conker/src/game_36680.c').read_text(),'func_15009870')
    assert hashlib.sha256(head.encode()).hexdigest()==json.loads((O/'owner-sdk-v11.json').read_bytes())['prefix_SHA256']
    contents,count,blobcount=vectors();include=O/'native-v16-vectors.inc';assert not include.exists();include.write_text(contents)
    def flags(opt):return native_command(opt)+['-fno-builtin','-fstrict-aliasing','-fno-tree-loop-distribute-patterns','-fsanitize=float-cast-overflow','-Wno-unused-local-typedefs','-Werror=lto-type-mismatch']+(['-flto']if opt!='-O0'else[])
    def runtime(label,opt,caller):
        p=O/('native-v16-runtime-'+label+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_text(head+'\n'+RUNTIME.replace('ACTUAL_PARENT','__attribute__((noinline,noclone))'+chr(10)+caller));q=subprocess.run(flags(opt)+['-c','-o',str(obj),str(p)],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-4500:];return obj
    def run(label,body,opt,rt):
        p=O/('native-v16-'+label+'.c');exe=p.with_suffix('.bin');assert not p.exists();p.write_text(head+'\n'+body+'\n');q=subprocess.run(flags(opt)+['-o',str(exe),str(p),str(rt)],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-4500:];q=subprocess.run([str(exe)],capture_output=True,timeout=45);assert not(q.stdout or q.stderr),(q.stdout+q.stderr)[-2000:];return q.returncode
    profiles=[];runtimes={}
    for opt in('-O0','-O2','-O3'):
        rt=runtime(opt[1:],opt,parent);runtimes[opt]=rt;code=run(opt[1:],root,opt,rt);assert code==0,(opt,code);profiles.append(dict(profile=opt,cases=count,exit=code));print(json.dumps(profiles[-1]),flush=True)
    controls={'wrong_first_asset':('firstDescriptor.field34 = 427;','firstDescriptor.field34 = 426;'),'wrong_second_asset':('secondDescriptor.field34 = 428;','secondDescriptor.field34 = 429;'),'wrong_first_selector':('firstDescriptor.field2 = 1;','firstDescriptor.field2 = 2;'),'wrong_first_scale':('firstState.scale = 226.0f;','firstState.scale = 225.0f;'),'wrong_first_state_size':('sizeof(firstState)','sizeof(firstState)-4'),'wrong_child_selector':('childLink.header.unk1 = 8;','childLink.header.unk1 = 9;'),'late_link_owner_recapture':('            memcpy((u8 *)child + 0x18, &childLink.owner','            childLink.owner = created;\n            memcpy((u8 *)child + 0x18, &childLink.owner'),'wrong_second_mode':('func_1513B5E0(&secondDescriptor, 1,','func_1513B5E0(&secondDescriptor, 0,')}
    killed=[]
    for name,(a,b)in controls.items():
        assert a in root,name;code=run('bad-'+name,root.replace(a,b),'-O2',runtimes['-O2']);assert code!=0,(name,'Ineffective C control');killed.append(dict(name=name,exit=code));print(json.dumps(killed[-1]),flush=True)
    dispatch=[]
    for name,caller in(('wrong_forwarded_word',parent.replace('func_15108850(arg0);','func_15108850(arg1);')),('double_dispatch',parent.replace('func_15108850(arg0);','func_15108850(arg0);\n    func_15108850(arg0);'))):
        assert caller!=parent;rt=runtime(name,'-O2',caller);code=run('bad-'+name,root,'-O2',rt);assert code!=0,(name,'Ineffective parent control');dispatch.append(dict(name=name,exit=code));print(json.dumps(dispatch[-1]),flush=True)
    row=dict(passed=True,cases_per_profile=count,profiles=profiles,actual_complete_C_parent_executed=True,actual_parent_preserved_as_native_ABI_boundary_after_prefill=True,actual_parent_words=9,two_translation_units=True,strict_aliasing_LTO_and_fatal_LTO_type_mismatch_at_O2_O3=True,UBSan_and_float_cast_overflow_traps_enabled=True,native_entry_alignment_and_uniform_stack_prefill_explicit=True,all_10344_public_bytes_and_each_helper_argument_packet_prefix_and_boundary_observation_checked=True,only_typed_scalar_endianness_and_actual_pointer_tokens_canonicalized=True,no_retained_bytes_masked=True,output_storage_has_actual_u32_array_lifetimes=True,vectors_from_original_MIPS_not_a_C_port=True,guest_only_incoming_home_alias_cases_excluded_from_native=True,unique_wire_blobs=blobcount,effective_C_controls=killed,effective_dispatch_controls=dispatch,source_SHA256=sha(O/'candidate-v9.c'),vector_SHA256=sha(include),source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
