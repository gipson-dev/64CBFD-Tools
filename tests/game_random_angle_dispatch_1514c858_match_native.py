"""SDK32 angular body and typed caller with independent call/seed/state signatures."""
from tools.tests.game_random_angle_dispatch_1514c858_match_guest import *
import re,subprocess
from tools.tests.test_game_projected_packet_draw import native_command
def definition(text,name):
    m=re.search(r'(?m)^void '+name+r'\([^;{}]*\)\s*\{',text);assert m;a=text.index('{',m.start());depth=0
    for t in re.finditer(r'/\*[\s\S]*?\*/|//[^\n]*|[{}]',text[a:]):
        if t[0]=='{':depth+=1
        elif t[0]=='}':
            depth-=1
            if not depth:return text[m.start():a+t.end()]
    raise AssertionError(name)
def mix(h,v):return U((h^v)*16777619)
def snap_hash(h,s):
    table,hi,lo,marks,a,b=s
    for v in(*table,hi,lo,*marks,a,b):h=mix(h,v)
    return h
def signature(c,m,calls,obs):
    h=2166136261
    for(t,args),s in zip(calls,obs):
        h=mix(h,t);h=mix(h,len(args))
        for v in args:h=mix(h,v)
        h=snap_hash(h,s)
    return snap_hash(mix(h,len(calls)),snapshot(m,c))
def cases():
    for c in corpus():
        if c.selector&255>=28:continue
        if half(c.count)>0 and half(abs(half(c.high)-half(c.low))+1)==0:continue
        if any(not math.isfinite(floating(v))or abs(floating(v))>1e20 for v in(c.x,c.y,c.z,c.radius,c.extra)):continue
        yield c
    for context in(1,0x80000000,0xffffffff):yield Case(context=context,mutation=16,real=1,count=3,start=-32768)
    yield Case(count=32767,fail=32766,real=0,mutation=16,start=319,selector=9)
def harness():
    text=(O/'selected-source-v15.c').read_text();target=definition(text,FN)
    typedefs='\n'.join(line for line in text.splitlines()if line.startswith('typedef s32 (*RadialCallback176A00)')or line.startswith('typedef s32 (*AngularCallback176A00)'))
    assert len(typedefs.splitlines())==2;rows=[]
    for c in cases():
        m,calls,obs,trapped=reference(fixture(c),c);assert not trapped;rows.append([U(v)for v in c.__dict__.values()]+[signature(c,m,calls,obs)])
    code=r'''#include <ultra64.h>
typedef char ABI32[sizeof(void*)==4&&sizeof(s32)==4&&sizeof(s16)==2&&sizeof(u8)==1&&sizeof(f32)==4&&sizeof(u64)==8?1:-1];
TYPEDEFS
typedef struct{u32 FIELD_NAMES;}Case;
static const Case rows[]=ROWS;
static const u32 sineTable[65]=SINE_TABLE;
RadialCallback176A00 D_8008AA00[256];
static const Case*input;static u32 hashValue,calls,error,marks[3],contextWords[2],sinCount,randCount,callbackCount;static u64 seedValue;
static f32 real(u32 v){union{u32 u;f32 f;}x;x.u=v;return x.f;}
static u32 word(f32 v){union{u32 u;f32 f;}x;x.f=v;return x.u;}
static u32 mix(u32 h,u32 v){return(h^v)*16777619u;}
static u32 target(RadialCallback176A00 p);
static u32 snapshot(u32 h){u32 i;for(i=0;i<28;i++)h=mix(h,target(D_8008AA00[i]));h=mix(h,(u32)(seedValue>>32));h=mix(h,(u32)seedValue);for(i=0;i<3;i++)h=mix(h,marks[i]);h=mix(h,contextWords[0]);return mix(h,contextWords[1]);}
static void observe(u32 t,u32 n,const u32*args){u32 i;hashValue=mix(hashValue,t);hashValue=mix(hashValue,n);for(i=0;i<n;i++)hashValue=mix(hashValue,args[i]);hashValue=snapshot(hashValue);calls++;}
static void effect(u32 t,u32 ordinal);
f32 func_151423D8(u8 angle){u32 a=angle,index=a&64?64-(a&63):a&63,v=sineTable[index],args[1]={a};
 observe(0x151423d8,1,args);if((a&192)!=0&&(a&192)!=192)v^=0x80000000u;effect(0x151423d8,sinCount++);return real(v);
}
s32 func_150ADA20(void){u64 mixed;u32 value;observe(0x150ada20,0,(const u32*)0);
 if(input->real){mixed=((seedValue<<63)>>31)|((seedValue<<31)>>32);mixed^=(seedValue<<44)>>32;seedValue=((mixed>>20)&4095)^mixed;value=(u32)seedValue;}
 else value=input->random+randCount*0x9e3779b9u;effect(0x150ada20,randCount++);return(s32)value;
}
#define ARGS s32 kind,s16 index,f32 x,f32 y,f32 z,f32 sx,f32 sy,f32 sz,s32 angle,s32 start,f32 radius,s32 style,f32 extra,s32 context,u8 channel
#define PASS kind,index,x,y,z,sx,sy,sz,angle,start,radius,style,extra,context,channel
static s32 event(u32 t,ARGS){u32 ordinal=callbackCount++,args[15]={(u32)kind,(u32)(s32)index,word(x),word(y),word(z),word(sx),word(sy),word(sz),(u32)angle,(u32)start,word(radius),(u32)style,word(extra),(u32)context,channel};
 observe(t,15,args);effect(t,ordinal);return ordinal==input->fail?0:(input->salt&1?(s32)0x80000000u:1);
}
static s32 callback(ARGS){return event(0x19010000,PASS);}
static s32 alternate(ARGS){return event(0x19010004,PASS);}
typedef char CompatibleFixtureCallback[__builtin_types_compatible_p(__typeof__(&callback),AngularCallback176A00)&&__builtin_types_compatible_p(__typeof__(&alternate),AngularCallback176A00)?1:-1];
static u32 target(RadialCallback176A00 p){if(!p)return 0;if(p==(RadialCallback176A00)callback)return 0x19010000;if(p==(RadialCallback176A00)alternate)return 0x19010004;error=91;return 0;}
static void effect(u32 t,u32 ordinal){u32 field=t==0x151423d8?0:t==0x150ada20?1:2;marks[field]++;
 if(!ordinal){if((input->mutation&1)&&t==0x151423d8)D_8008AA00[input->selector&255]=(RadialCallback176A00)alternate;
  if((input->mutation&2)&&t==0x150ada20)D_8008AA00[input->selector&255]=0;
  if((input->mutation&4)&&field==2)D_8008AA00[input->selector&255]=0;
  if((input->mutation&8)&&field==2)D_8008AA00[input->selector&255]=(RadialCallback176A00)alternate;}
 if(field==2){if(input->mutation&16){contextWords[0]^=input->context+ordinal+1;contextWords[1]=ordinal*0x10203u+input->channel;}
  if(input->mutation&32)D_8008AA00[(input->selector+1)&255]=(RadialCallback176A00)alternate;
  if(input->mutation&64)seedValue^=((u64)0x12345678<<32)|(u32)(ordinal+0x89abcdefu);}
}
TARGET_BODY
void qualified_caller(f32,f32,f32,f32,s16,s16,s16,s16,u8,s32,f32,s32,u8);
static u32 run(void){u32 row,i;
 for(row=0;row<sizeof(rows)/sizeof(rows[0]);row++){input=rows+row;hashValue=2166136261u;calls=error=sinCount=randCount=callbackCount=0;
  for(i=0;i<3;i++)marks[i]=0;contextWords[0]=0x13579bdf;contextWords[1]=0x2468ace0;seedValue=((u64)input->seed_high<<32)|input->seed_low;
  for(i=0;i<256;i++)D_8008AA00[i]=0;D_8008AA00[input->selector&255]=input->mode?(RadialCallback176A00)callback:0;
  qualified_caller(real(input->x),real(input->y),real(input->z),real(input->radius),(s16)input->start,(s16)input->low,(s16)input->high,(s16)input->count,(u8)input->selector,(s32)input->style,real(input->extra),(s32)input->context,(u8)input->channel);
  hashValue=snapshot(mix(hashValue,calls));
  if(error||hashValue!=input->wanted){u32 debug[4]={row,input->wanted,hashValue,error};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(debug),"d"(16):"memory");return 1+row%240;}
 }return 0;
}
__attribute__((force_align_arg_pointer))void _start(void){u32 status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
'''
    replace_map={'TYPEDEFS':typedefs,'FIELD_NAMES':','.join(Case.__dataclass_fields__)+',wanted','ROWS':'{'+','.join('{'+','.join(hex(v)+'u'for v in row)+'}'for row in rows)+'}',
                 'SINE_TABLE':'{'+','.join(hex(v)+'u'for v in SINE_BITS)+'}','TARGET_BODY':target}
    for k,v in replace_map.items():code=code.replace(k,v)
    caller='''#include <ultra64.h>
void func_1514C858(f32,f32,f32,f32,s16,s16,s16,s16,u8,s32,f32,s32,u8);
void qualified_caller(f32 x,f32 y,f32 z,f32 r,s16 a,s16 l,s16 h,s16 n,u8 selector,s32 style,f32 extra,s32 context,u8 channel){func_1514C858(x,y,z,r,a,l,h,n,selector,style,extra,context,channel);}
'''
    return code,caller,len(rows)
def main():
    assert json.loads((O/'guest-v18.json').read_bytes())['passed']and not(O/'native-v20.json').exists()
    code,caller,count=harness();source=O/'native-harness-v20.c';other=O/'native-caller-v20.c';assert not source.exists()and not other.exists();source.write_text(code);other.write_text(caller);runs=[]
    def build_run(src,exe,opt):
        command=native_command(opt)+['-fstrict-aliasing','-fno-builtin','-flto','-Werror=lto-type-mismatch','-Wno-cast-function-type',str(src),str(other),'-o',str(exe)]
        q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/(exe.name+'-build.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-4000:]
        q=subprocess.run([str(exe)],cwd=R,capture_output=True);(O/(exe.name+'-run.bin')).write_bytes(q.stdout+q.stderr)
        return q.returncode,command,struct.unpack('<4I',q.stdout)if len(q.stdout)==16 else q.stdout[:64].hex()
    for opt in('-O0','-O2','-O3'):
        status,command,debug=build_run(source,O/('native-v20-'+opt[1:]),opt);assert status==0,(opt,status,debug)
        runs.append(dict(optimization=opt,cases=count,exit=status,command=command));print(json.dumps(dict(optimization=opt,cases=count,exit=status)),flush=True)
    changes={'start-word-width':('angle, (s16)start, radius','angle, (u8)start, radius'),
             'signed-modulus':('(u32)func_150ADA20() % (u32)(s32)span','func_150ADA20() % (s32)span'),
             'inclusive-span':(' + 1);',' + 2);'),'zero-count':('if ((s16)count > 0)','if ((s16)count >= 0)'),
             'kind':('callback(3, index','callback(2, index'),'early-stop':('if (!callback(','if (callback('),
             'vertical-sign':('y - radius * quarter','y + radius * quarter'),
             'live-table':('        do {\n','        callback = (AngularCallback176A00)*entry;\n        do {\n')};controls=[]
    # The direct loop computes all three coordinates before consulting the table.
    slot = 'D_8008AA00[selector]'
    direct = 'if (' + slot + ' != 0)' in code
    if direct:
        changes.update({
            'start-word-width': ('(s16)start, radius, arg9', '(u8)start, radius, arg9'),
            'kind': ('3, index, pointX', '2, index, pointX'),
            'early-stop': ('if (!((AngularCallback176A00)', 'if (((AngularCallback176A00)'),
            'live-table': (slot, 'cachedEntry'),
        })
    for label,(old,new)in changes.items():
        assert old in code,label;bad=code.replace(old,new)
        if label == 'live-table' and direct:
            assert code.count(slot) == 2 and bad.count('        do {') == 1
            bad = bad.replace('        do {', '        { RadialCallback176A00 cachedEntry = ' + slot + ';\n        do {')
            bad = bad.replace('while (index < (s16)count);', 'while (index < (s16)count); }')
        elif label=='live-table':
            line='            callback = (AngularCallback176A00)*entry;';assert bad.count(line)==1;bad=bad.replace(line,'')
        f=O/('native-negative-v20-'+label+'.c');assert not f.exists();f.write_text(bad)
        status,_,debug=build_run(f,f.with_suffix(''),'-O2');assert status>0 and isinstance(debug,tuple),(label,status,debug);controls.append(dict(label=label,exit=status,debug=debug))
    q=dict(passed=True,cases_per_optimization=count,native_executions=count*3,runs=runs,exact_target_body=True,SDK32_strict_aliasing_trapping_UBSan_LTO=True,
           paired_narrow_formal_declarations_match_separate_caller_TU=True,defined_callback_pointer_roundtrip_to_compatible_fixture_type=True,compatible_fixture_signature_statically_checked=True,only_intentional_function_pointer_conversion_warning_disabled=True,
           wide_signed_start_and_all15_constructor_words_observed=True,independent_call_seed_and_public_state_signatures=True,
           actual_quarter_wave_table_and_64bit_RNG_C_model_replayed=True,one32767_callback_long_loop_case=True,
           positive_count_zero_span_and_nonfinite_extensions_excluded=True,effective_negatives=controls,source_installed=False,matching_credit=0)
    (O/'native-v20.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k!='runs'}),flush=True)
if __name__=='__main__':main()
