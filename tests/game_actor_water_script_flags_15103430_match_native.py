"""SDK32 root plus unchanged C variadic helper and actual integer-word dispatcher."""
from tools.tests.game_actor_water_script_flags_15103430_match_guest import *
from tools.tests.game_actor_water_script_flags_15103430_match_interfaces import header,body
from tools.tests.test_game_projected_packet_draw import native_command
N=O/'native-v19';SIZE=12328;HEAD=128+2*SIZE;EVENT=72
def flip(b,words):
    b=bytearray(b)
    for i in words:b[i:i+4]=b[i:i+4][::-1]
    return bytes(b)
def banks(m):return flip(data(m,ACTOR,4096),(0x84,0x3d0))+data(m,RECORD,4096)+data(m,OTHER,4096)+b''.join(read(m,p).to_bytes(4,'little')for p in(CATEGORY,COUNT,*range(BUFFER,BUFFER+32,4)))
H=header()+r'''
extern const u8 vectors[],vectors_end[];extern const u8*row;extern u32 observed;
void fail(void);void reset(void);void compare_banks(const u8*);void *map_region32(u32,u32);
s32 query_provider(s32,s32,s32*);void direct_call(s32);void table_call(s32,s32);
static inline u32 word(const u8*p){return(u32)p[0]|(u32)p[1]<<8|(u32)p[2]<<16|(u32)p[3]<<24;}
'''
P=r'''#include "types.h"
const u8*row;u32 observed;
static void equal(u32 a,u32 b){if(a!=b)fail();}
void compare_banks(const u8*p){u32 i,j;const u32 bases[3]={0x30000,0x50000,0x70000};for(i=0;i<3;i++)for(j=0;j<4096;j++)if(((u8*)bases[i])[j]!=*p++)fail();equal((u32)D_800BE9F0,word(p));p+=4;equal((u32)D_800D3840,word(p));p+=4;for(i=0;i<8;i++){equal((u32)D_800D2F60[i],word(p));p+=4;}}
s32 query_provider(s32 selector,s32 key,s32*params){const u8*e=row+24784+72*observed;struct108*a=(struct108*)0x30000;struct127*r=(struct127*)0x50000;u32 i,n,mode=word(row+12);if(observed++>=word(row+16))fail();equal((u32)selector,word(e));equal((u32)key,word(e+4));equal((u32)params,0x800d2f60);for(i=0;i<8;i++)equal((u32)params[i],word(e+8+4*i));equal((u32)a->unk84,word(e+40));equal(a->unk23D,word(e+44));equal((u32)a->unk3D0,word(e+48));equal(a->unk3D0->in_water,word(e+52));equal((u32)D_800BE9F0,word(e+56));equal((u32)D_800D3840,word(e+60));equal(r->in_water,word(e+64));equal(((struct127*)0x70000)->in_water,word(e+68));n=observed;
 if(mode&1)a->unk84=(s32)((u32)a->unk84^0xa5a50200U^n);
 if(mode&2){a->unk23D=(u8)(a->unk23D+17+n);a->unk3D0=(struct127*)0x70000;r->in_water^=255;D_800BE9F0=(s32)(0x34+n);}
 if(mode&4)D_800D3840=(s32)(0xdead0000U+n);
 if(mode&8)D_800D2F60[2]=(s32)((u32)D_800D2F60[2]^0x55aa0000U^n);
 return(s32)word(row+32+4*(n-1));}
void reset(void){observed=0;}
'''
D=r'''#include "types.h"
void fail(void){u32 message[3]={word(row+24),observed,word(row+12)};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(message),"d"(12):"memory");__asm__ volatile("int $0x80"::"a"(1),"b"(42));__builtin_unreachable();}
__attribute__((used,noinline))static int run(void){u32 i,j,k,route;const u8*p;const u32 pages[10]={0x30000,0x50000,0x70000,0x90000,0x800be000,0x800d3000,0x800d2000,0x80088000,0x80089000,0x800b0000},bases[3]={0x30000,0x50000,0x70000};for(i=0;i<10;i++)if((u32)map_region32(pages[i],4096)!=pages[i])return 43;D_80088498[3]=query_provider;D_80089670[15]=func_15103430;D_800B0DF0=(u8*)0x90000;if(word(vectors)!=0x3039334e)return 90;row=vectors+8;for(k=0;k<word(vectors+4);k++){if(word(row)!=24784+72*word(row+16))return 91;for(route=0;route<2;route++){reset();p=row+128;for(i=0;i<3;i++)for(j=0;j<4096;j++)((u8*)bases[i])[j]=*p++;D_800BE9F0=(s32)word(p);p+=4;D_800D3840=(s32)word(p);p+=4;for(i=0;i<8;i++){D_800D2F60[i]=(s32)word(p);p+=4;}D_800B0DF0[15]=(u8)word(row+20);if(route||!word(row+20))table_call(0x30000,(s32)word(row+4));else direct_call(0x30000);if(observed!=word(row+16))fail();compare_banks(row+12456);}row+=word(row);}return row!=vectors_end;}
__asm__(".text\n.globl _start\n_start:\nand $-16,%esp\ncall run\nmov %eax,%ebx\nmov $1,%eax\nint $0x80\n");
'''
def windows(p):
    p=p.resolve();assert p.parts[:2]==('/','mnt');return p.parts[2].upper()+':'+chr(92)+str(Path(*p.parts[3:])).replace('/',chr(92))
def main():
    dest=O/'native-v19.json';assert not dest.exists();N.mkdir(exist_ok=True)
    # Compress the owned output directory so new vectors/executables inherit
    # NTFS compression. File contents and frozen artifacts remain unchanged.
    assert N.resolve().is_relative_to(O.resolve());q=subprocess.run(['/mnt/c/Windows/System32/compact.exe','/C','/I','/Q',windows(N)],capture_output=True);(N/'directory-compression.log').write_bytes(q.stdout+q.stderr);assert q.returncode==0
    corpus=[Case(category=cat,connected=1,returns=tuple((bits>>i)&1 for i in range(6)),water=water,mutation=mode,tag=bits+128,seed=bits,flags=(0,0xffffffff,0x87654321)[bits%3])for cat,bits,water,mode in itertools.product((0x34,0x30,0x2d,0),range(16),(0,1),(0,15))]
    corpus=corpus[::3]+[Case(category=cat,mode=0,connected=1,seed=i)for i,cat in enumerate((0,0x34,0x30,0x2d))]+[Case(category=cat,connected=1,returns=(v,)*6,tag=255,water=255,flags=v)for cat,v in itertools.product((0x34,0x30,0x2d),(0x80000000,0xffffffff))]
    corpus +=[Case(category=0x2d,connected=1,returns=values,mutation=mode)for values,mode in itertools.product(((0,0,0,0,0,1),(0,0,0,0,1,0)),(0,15))]
    rows=[]
    for c in corpus:
        m=Machine(streams()[0],c);initial=m.initial
        if c.mode:r=Reference(initial,c).run();m.run();assert observation(m)==(public(r.m,c),r.calls,r.snaps)
        else:r=Reference(initial,c)
        records=[(a,snap)for(t,a),snap in zip(r.calls,r.snaps)if t==PROVIDER];h=[HEAD+EVENT*len(records),c.category,c.water,c.mutation,len(records),c.mode,len(rows),c.tag,*c.returns,*([0]*18)];assert len(h)==32
        row=struct.pack('<32I',*map(U,h))+banks(initial)+banks(r.m)
        for a,snap in records:
            actor,record,other,glob=snap;flags=struct.unpack_from('>I',actor,0x84)[0];link=struct.unpack_from('>I',actor,0x3d0)[0];water=record[0xad]if link==RECORD else other[0xad];values=[a[0],a[1],*struct.unpack_from('>8I',glob,8),flags,actor[0x23d],link,water,*struct.unpack_from('>2I',glob),record[0xad],other[0xad]];assert len(values)==18;row+=struct.pack('<18I',*values)
        assert len(row)==h[0];rows.append(row)
    vectors=N/'vectors.bin';vectors.write_bytes(struct.pack('<2I',0x3039334e,len(rows))+b''.join(rows))
    caller=(O/'original-caller-source-v11.c').read_text();caller=caller[caller.index('void func_15130230('):]
    helper=(O/'original-query-body-v11.c').read_text()
    sources=(('types.h',H),('target.c','#include "types.h"\n'+body()),('providers.c',P+'\n'+helper),('driver.c',D),('caller.c','#include "types.h"\n'+caller+'\nvoid direct_call(s32 actor){func_15103430(actor);}\nvoid table_call(s32 actor,s32 context){func_15130230(actor,context);}\n'))
    for n,s in sources:(N/n).write_text(s)
    (N/'vectors.s').write_text('.section .rodata\n.globl vectors,vectors_end\nvectors:\n.incbin "'+vectors.relative_to(R).as_posix()+'"\nvectors_end:\n.section .note.GNU-stack,"",@progbits\n');(N/'map.s').write_bytes((R/'tools/tests/fixtures/game_actor_quad_vertices_150ae36c_map.s').read_bytes())
    names=('D_800BE9F0','D_800D3840','D_800D2F60','D_80088498','D_80089670','D_800B0DF0');(N/'bindings.s').write_text('\n'.join('.globl '+n+'\n.set '+n+',0x%X'%SYMBOLS[n]for n in names)+'\n.section .note.GNU-stack,"",@progbits\n')
    changes={'water-predicate':('in_water == 1','in_water == 0'),'water-mask':('0x01000000','0x02000000'),'first-selector':('0x406D','0x406C'),'tag-snapshot':('0x403D, 6, queryFlags)','0x403D, 6, actor->unk23D | 0x9000)'),'constant-last-query':('6, 0x9000)','6, queryFlags)'),'preserved-flags':('actor->unk84 |= 0x200;','actor->unk84 = 0x200;'),'sign-bit':('0x80000000U','0x40000000U'),'short-circuit':(' ||',' &&')};results=[]
    for opt in('-O0','-O2','-O3'):
        flags=native_command(opt)+['-fno-builtin','-fstrict-aliasing','-Werror=lto-type-mismatch','-I',str(N)]+(['-flto']if opt!='-O0'else[])
        for label,change in[('positive',None),*changes.items()]:
            selected=N/'target.c'
            if change:
                a,b=change;assert a in body(),label;selected=N/(label+'.c');selected.write_text('#include "types.h"\n'+body().replace(a,b))
            exe=N/(opt[1:]+'-'+label+'.exe');q=subprocess.run(flags+[str(selected),str(N/'providers.c'),str(N/'driver.c'),str(N/'caller.c'),str(N/'vectors.s'),str(N/'map.s'),str(N/'bindings.s'),'-o',str(exe)],cwd=R,capture_output=True,text=True);exe.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stderr)
            q=subprocess.run([str(exe)],capture_output=True,timeout=30);assert q.returncode==(0 if label=='positive'else 42),(opt,label,q.returncode,q.stdout.hex(),q.stderr);results.append(dict(profile=opt,label=label,exit=q.returncode));print(opt,label,q.returncode,flush=True)
    row=dict(passed=True,vectors=len(rows),positive_entries=len(rows)*6,profiles=['O0','O2-LTO','O3-LTO'],source_translation_units=4,SDK32_strict_aliasing_UBSan_fatal_LTO_types=True,actual_C_variadic_helper_and_dispatcher_bodies_unchanged=True,direct_root_and_actual_slot15_calls=True,mode0_skips_root=True,complete_three4096_byte_banks_and40_script_global_bytes_equal=True,all_provider_parameters_buffer_words_and_relevant_actor_fields_observed=True,no_output_byte_exclusions=True,native_callback_bindings_typed_not_guest_function_addresses=True,providers_bounded=True,guest_private_home_mutations_and_hardware_not_claimed=True,effective_C_controls=len(changes)*3,results=results,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='results'}),flush=True)
if __name__=='__main__':main()
