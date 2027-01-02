"""Native32 SDK semantics, endian-aware defined bytes and effective controls."""
from tools.tests import game_stage_threshold_factory_1516295c_guest as g
from tools.tests import game_stage_threshold_factory_1516295c_guest_qualification as gq
from tools.tests import game_stage_threshold_factory_1516295c_fp32 as fp
import json,struct,subprocess
from tools.tests.test_game_projected_packet_draw import native_command
def main(context=None):
    if context is None:
        from tools.experiments import game_stage_threshold_factory_1516295c_match as p
    else:
        p=context
    saved=p.O;p.O=saved/'native-fp';p.O.mkdir(exist_ok=True)
    try:fp.prepare(p)
    finally:p.O=saved
    source=(p.O/'selected-source.c').read_text();lo=source.index(p.SIGNATURE+' {');hi=source.index('\n}',lo)+2;body=source[lo:hi]
    rows=bytearray();cases=list(gq.cases());prior=g.args;g.args=gq.arguments
    try:
        for c in cases:
            initial=g.fixture(c);end,calls,obs,env,result=g.reference(initial,c)
            tables=[g.read(initial,g.symbols()[n]+4*i) for n in g.TABLES for i in range(5)]
            header=obs[0][1] if calls else bytes(6);packet=obs[1][1] if len(calls)==2 else bytes(48)
            rows.extend(struct.pack('<48I',*g.args(c),*tables,c.outcome,c.mutation,c.rm,len(calls),env.flags));rows.extend(header+packet+b'\0\0')
    finally:g.args=prior
    assert len(rows)==248*len(cases);f=p.O/'native-rows.bin';f.write_bytes(rows);asm=p.O/'native-rows.S';asm.write_bytes(('.section .rodata\n.balign 4\n.global fixture_rows\nfixture_rows:\n.incbin "'+f.relative_to(p.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n').encode())
    prefix='''#include <ultra64.h>
#include "structs.h"
'''+p.TYPE+'\n'+p.SIGNATURE+''';
struct225 *func_1516037C(Header *,struct226 *,s32,u8,s32);
void *memcpy(void *,const void *,u32);
f32 D_800A6880[5],D_800A6894[5],D_800A68A8[5],D_800A68BC[5],D_800A68D0[5],D_800A68E4[5];
typedef char native_ptr32[sizeof(void*)==4?1:-1];
typedef char header_overlap[__builtin_offsetof(StageThresholdPayload1516295C,header)==44?1:-1];
typedef char payload52[sizeof(StageThresholdPayload1516295C)==52?1:-1];
typedef char record24[__builtin_offsetof(struct225,unk18)==24?1:-1];
'''
    suffix=r'''
typedef struct {u32 a[13],tables[30],outcome,mutation,rm,count,flags;u8 header[6],packet[48],pad[2];} Row;
typedef char row248[sizeof(Row)==248?1:-1];extern const Row fixture_rows[ROWCOUNT];
static const Row *current;static u32 bad,calls;static Header *captured;static u8 storage[192] __attribute__((aligned(4)));
static f32 *tables[6]={D_800A6880,D_800A6894,D_800A68A8,D_800A68BC,D_800A68D0,D_800A68E4};
static u32 csr(void){u32 v;__asm__ volatile("stmxcsr %0":"=m"(v));return v;}
static void setcsr(u32 v){__asm__ volatile("ldmxcsr %0"::"m"(v));}
static u32 env(u32 rm){static const u32 map[]={0,3,2,1};return 0x1f80u|(map[rm]<<13);}
static u32 get(const void*p,u32 n){const u8*b=p;u32 i,v=0;for(i=0;i<n;i++)v|=(u32)b[i]<<(8*i);return v;}
static void put(void*p,u32 v,u32 n){u8*b=p;u32 i;for(i=0;i<n;i++)b[i]=(u8)(v>>(8*i));}
static void emit(u8*p,u32 v,u32 n){u32 i;for(i=0;i<n;i++)p[i]=(u8)(v>>(8*(n-i-1)));}
static u32 be(const u8*p,u32 n){u32 i,v=0;for(i=0;i<n;i++)v=(v<<8)|p[i];return v;}
static void header(u8*out,const Header*h){out[0]=(u8)h->unk0;out[1]=(u8)h->unk1;emit(out+2,(u16)h->unk2,2);out[4]=(u8)h->unk4;out[5]=0;}
static void packet(u8*out,const void*raw){const u8*b=raw;u32 i;for(i=0;i<9;i++)emit(out+i*4,get(b+i*4,4),4);for(i=36;i<46;i++)out[i]=b[i];emit(out+46,get(b+46,2),2);}
struct225 *func_1516037C(Header*h,struct226*owner,s32 size,u8 priority,s32 category){u32 i,j;u8 bytes[6];
 if(calls++!=0||current->count==0)bad=1;captured=h;header(bytes,h);for(i=0;i<5;i++)if(bytes[i]!=current->header[i])bad=1;
 if((u32)owner!=current->a[0]||(u32)size!=current->a[10]+48u||priority!=(current->a[11]&255)||(u32)category!=current->a[12])bad=1;
 if((csr()&0x603fu)!=((env(current->rm)|current->flags)&0x603fu))bad=1;
 if(current->mutation&1){for(i=0;i<5;i++)bytes[i]^=(u8)(0x31+i*17);h->unk0=(s8)bytes[0];h->unk1=(s8)bytes[1];h->unk2=(s16)be(bytes+2,2);h->unk4=(s8)bytes[4];h->pad5^=(u8)(0x31+5*17);}
 if(current->mutation&2)for(i=0;i<6;i++)for(j=0;j<5;j++)put(&tables[i][j],0x7fc01234u+j,4);
 return current->outcome?(struct225*)(storage+32):0;
}
void *memcpy(void*dst,const void*src,u32 n){u32 i;u8 out[48];
 if(calls++!=1||current->count!=2||n!=48||dst!=storage+56||(const u8*)src+44!=(const u8*)captured)bad=1;
 packet(out,src);for(i=0;i<48;i++)if(!(i>=41&&i<=43)&&out[i]!=current->packet[i])bad=1;
 if(n>52){bad=1;return dst;}for(i=0;i<n;i++)((u8*)dst)[i]=((const u8*)src)[i];return dst;
}
static s32 check(const Row*row){u32 i,j,expected;struct225 *result;u8 out[48];current=row;bad=calls=0;captured=0;
 for(i=0;i<192;i++)storage[i]=(u8)(((s32)i-32)*29+90);for(i=0;i<6;i++)for(j=0;j<5;j++)put(&tables[i][j],row->tables[i*5+j],4);
 setcsr(env(row->rm));result=func_1516295C((struct226*)row->a[0],(u8)row->a[1],(u8)row->a[2],(u8)row->a[3],(s16)row->a[4],(s8)row->a[5],(s8)row->a[6],(s8)row->a[7],(s8)row->a[8],(s8)row->a[9],(s32)row->a[10],(u8)row->a[11],(s32)row->a[12]);
 expected=row->count==2;if(result!=(expected?(struct225*)(storage+32):0)||calls!=row->count||(csr()&0x603fu)!=((env(row->rm)|row->flags)&0x603fu))bad=1;
 if(expected){packet(out,storage+56);for(i=0;i<48;i++)if(!(i>=41&&i<=43)&&out[i]!=row->packet[i])bad=1;}
 for(i=0;i<192;i++)if(!(expected&&i>=56&&i<104)&&storage[i]!=(u8)(((s32)i-32)*29+90))bad=1;
 for(i=0;i<6;i++)for(j=0;j<5;j++)if(get(&tables[i][j],4)!=((row->count&&row->mutation&2)?0x7fc01234u+j:row->tables[i*5+j]))bad=1;
 return bad?42:0;
}
static s32 main(void){u32 i;for(i=0;i<ROWCOUNT;i++)if(check(&fixture_rows[i]))return 42;return 0;}
__attribute__((force_align_arg_pointer,noreturn))void _start(void){s32 code=main();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
'''.replace('ROWCOUNT',str(len(cases)))
    base=native_command('-O2')+['-fstrict-aliasing','-frounding-math','-fsignaling-nans','-fno-sanitize-recover=all']
    def run(label,code,opt,wanted):
        f=p.O/(label+'.c');exe=p.O/(label+'.exe');f.write_bytes((prefix+code+'\n'+suffix).encode());args=[opt if a=='-O2' else a for a in base]+[str(f),str(asm),'-o',str(exe)];q=subprocess.run(args,cwd=p.R,capture_output=True,text=True);(p.O/(label+'-compile.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0,(label,q.stderr[-2500:]);q=subprocess.run([str(exe)],capture_output=True);assert q.returncode==wanted,(label,q.returncode,q.stdout,q.stderr);return dict(exit=q.returncode,source_sha256=p.sha(f),binary_sha256=p.sha(exe),command=args)
    profiles={opt:run('native-'+opt,body,'-'+opt,0) for opt in ('O0','O2','O3')};controls=[]
    changes=[('selector','selector >= 5','selector >= 4'),('table','D_800A6880[selector]','D_800A6894[selector]'),('subtraction','src.unk0 - src.unk4','src.unk0 + src.unk4'),('tag','src.unk25 = tag0','src.unk25 = tag1'),('threshold-equality','src.unkC < src.unk10','src.unkC <= src.unk10'),('reciprocal','1.0f / thresholdStep','2.0f / thresholdStep'),('header-flags','src.header.unk0 = flags','src.header.unk0 = kind'),('header-duration','src.header.unk2 = duration','src.header.unk2 = duration + 1'),('size','(u32)extraSize + 0x30u','(u32)extraSize + 0x31u'),('priority','extraSize + 0x30u), priority,','extraSize + 0x30u), kind,'),('copy-size','&src, 0x30','&src, 0x2F')]
    if 'thresholdStep' not in body:
        current = {
            'table': ('src.unk0 = D_800A6880', 'src.unk0 = D_800A6894'),
            'subtraction': ('[selector] - D_800A6894', '[selector] + D_800A6894'),
            'threshold-equality': ('src.unkC < D_800A68BC', 'src.unkC <= D_800A68BC'),
            'reciprocal': ('1.0f / D_800A68D0', '2.0f / D_800A68D0'),
        }
        changes = [(label, *current.get(label, (old, new))) for label, old, new in changes]
    for label,old,new in changes:assert body.count(old)==1,(label,old);controls.append(dict(label=label,**run('native-control-'+label,body.replace(old,new),'-O2',42)))
    report=dict(function=p.FN,cases_per_profile=len(cases),executions=len(cases)*3,profiles=profiles,effective_source_controls=controls,comparison_exit42_only=True,no_signal_or_UBSan_trap_counted=True,real_SDK_types=True,pointer_bytes=4,header_at_payload44=True,all45_defined_payload_bytes_exact=True,unspecified_payload_bytes=[41,42,43],unspecified_header_byte=5,copy_length_checked=48,header_mutation_endian_aware=True,provider_table_mutations=True,incoming_home_mutation_guest_only=True,all13_parameter_positions_varied=True,rounding_modes=4,strict_aliasing_trapping_UBSan=True,FP_backend='Masked SSE only; no R4300 exception claim',source_installed=False,matching_credit=0)
    (p.O/'native.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps({k:v for k,v in report.items() if k not in ('profiles','effective_source_controls')}),flush=True)
if __name__=='__main__':main()
