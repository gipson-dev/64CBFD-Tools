"""Concrete SDK32 layouts, function types and independently relocated GNU images."""
from tools.tests.game_crossing_effect_150e5fd0_match_qualify import *
from tools.tests.test_game_projected_packet_draw import native_command
def header():
    s=(O/'selected-v12.c').read_text();a=s.index('typedef struct {');b=s.index('/* Create a moving effect',a)
    return '#include <ultra64.h>\n#include "structs.h"\n'+s[a:b]+'\nvoid *func_150E5FD0(struct17*,struct17*,f32,f32,f32,u8,s32,u8,u8,s16,s8);\n'
def body():
    s=(O/'selected-v12.c').read_text();a=s.index('void *func_150E5FD0(');b=s.index('\n\nextern f32 D_',a);return s[a:b].rstrip()+'\n'
def main():
    dest=O/'interfaces-v16.json';assert not dest.exists();objs=(RAW,O/'original-v12.o',O/'selected-v12-generated.o');links=0
    names={n for p in objs for rows in parse_object(p)[2].values()for _,n in rows};functions={n for p in objs for rows in parse_object(p)[2].values()for kind,n in rows if kind=='R_MIPS_26'}
    for layout,low in enumerate((0,0x7ff4,0x7ffc,0x8000,0xfffc)):
        syms=dict(SYMBOLS)
        for i,n in enumerate(sorted(names)):syms[n]=(0x15700000 if n in functions else 0x80700000)+i*0x10000+low
        images=[]
        for j,p in enumerate(objs):
            offset=parse_object(p)[1][FN]['value'];script=O/('link-v16-%d-%d.ld'%(layout,j));script.write_text('SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } }\n'%(ENTRY-offset)+'\n'.join(n+' = 0x%X;'%syms[n]for n in sorted(names))+'\n');elf=script.with_suffix('.elf')
            q=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-o',str(elf),str(p)],cwd=C,capture_output=True,text=True);script.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            data=elf.read_bytes();at=elf_slot_offset(data,ENTRY,608);actual=struct.unpack('>152I',data[at:at+608]);assert actual==tuple(bound_blob(*payload(p,FN),syms));images.append(actual);links+=1
        assert normalized(images[0])==images[1]==images[2]
    specs={
      'root':'__builtin_types_compatible_p(__typeof__(func_150E5FD0),void*(struct17*,struct17*,f32,f32,f32,u8,s32,u8,u8,s16,s8))',
      'factory':'__builtin_types_compatible_p(__typeof__(func_1513D524),void*(void*,u8,u8,u8,u8,u8,s32,u8,s32))',
      'collision':'__builtin_types_compatible_p(__typeof__(func_150AC9C0),s32(f32,f32,f32,f32,f32,f32,s32,void*,f32*,f32*,f32*,f32*,s32*,s32,f32))',
      'dot':'__builtin_types_compatible_p(__typeof__(func_15144A74),f32(f32*,f32*))',
      'zone':'__builtin_types_compatible_p(__typeof__(func_15145C90),u8(s32))',
      'rng':'__builtin_types_compatible_p(__typeof__(func_150ADA20),s32(void))',
      'copy':'__builtin_types_compatible_p(__typeof__(memcpy),void*(void*,const void*,u32))',
      'request_size':'sizeof(CrossingEffectRequest150E5FD0)==88','state_size':'sizeof(CrossingEffectState150E5FD0)==48','vector_size':'sizeof(struct17)==12'}
    for typ,fields in [('CrossingEffectRequest150E5FD0',dict(kind=0,retained01=1,mode=2,lifetime=4,retained06=6,field08=8,field0C=12,red=16,green=17,blue=18,alpha=19,width=20,height=24,position=28,direction=40,field34=52,speed=56,field3C=60,flags=64,subtype=68,opacity=69,retained46=70)),('CrossingEffectState150E5FD0',dict(flags=0,retained01=1,normal=4,auxiliary10=16,auxiliary14=20,retained18=24,side=40,callback=44,retained2D=45))]:
        for f,at in fields.items():specs[typ+'_'+f]='__builtin_offsetof('+typ+','+f+')=='+str(at)
    source=header()+body()+'\nvoid *typed_call(struct17*p,struct17*d){return func_150E5FD0(p,d,1.f,2.f,3.f,255,-1,1,254,-32768,-1);}\n';good=bad=0
    for opt in('-O0','-O2'):
        for label in('positive',*specs):
            p=O/('SDK-v16-'+opt[1:]+'-'+label+'.c');p.write_text(source+''.join('typedef char pin_'+k+'[('+('!('+v+')'if k==label else v)+')?1:-1];\n'for k,v in specs.items()))
            q=subprocess.run(native_command(opt)+['-fno-builtin','-c',str(p),'-o',str(p.with_suffix('.o'))],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            if label=='positive':assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;good+=1
            else:assert q.returncode and q.stderr,label;bad+=1
    row=dict(passed=True,GNU_links=links,independent_layouts=5,all152_words_raw_transport_original_padded_equal=True,quiet_SDK_typed_caller_compiles=good,ABI_size_offset_rejections=bad,descriptor_bytes=88,payload_bytes=48,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
