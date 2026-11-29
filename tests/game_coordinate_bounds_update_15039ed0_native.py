"""SDK native32 pair, typed pointer returns, complete public bytes and controls."""
from pathlib import Path
from tools.experiments import game_coordinate_bounds_update_15039ed0_packet as target_packet
from dataclasses import replace
import hashlib,json,math,struct,subprocess,sys
root=target_packet.ROOT;out=target_packet.OUT
from tools.tests import game_coordinate_bounds_update_15039ed0_reference as guest
from tools.tests.test_game_projected_packet_draw import native_command
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.tests.game_animation_timeline_oracle import floating,bits

HEADER='''#include <ultra64.h>
typedef struct {u8 *object;u8 retained04[0x328];} CoordinateBoundsActorSlot;
extern CoordinateBoundsActorSlot D_800CC5E8[];
u8 *func_15039A54(s32,s32);
f32 *func_15039A78(f32 *,f32 *,f32 *,f32 *,f32,f32,s32);
f32 *func_15039ED0(s32,f32 *,f32 *,f32 *,f32 *,f32,f32,s32,s32);
'''
HARNESS=r'''
typedef struct {u8 retained00[44];s32 category;u8 retained30[16];} Owner;
typedef char layout[(sizeof(void*)==4&&sizeof(f32)==4&&sizeof(s32)==4&&sizeof(CoordinateBoundsActorSlot)==812&&sizeof(Owner)==64&&__builtin_offsetof(Owner,category)==44)?1:-1];
CoordinateBoundsActorSlot D_800CC5E8[8];static Owner owner;
static f32 values[16],tables[3][6];static u8 expected[6696];static const Row *row;static u32 calls,error;
static u32 word(const void *p){u32 result;__builtin_memcpy(&result,p,4);return result;}
static f32 real(u32 b){f32 result;__builtin_memcpy(&result,&b,4);return result;}
static u8 *region(u32 i){switch(i){case 0:return(u8*)D_800CC5E8;case 1:return(u8*)&owner;case 2:return(u8*)values;default:return(u8*)tables;}}
static const u32 lengths[4]={6496,64,64,72};
u8 *func_15039A54(s32 index,s32 mode){calls++;if(index!=(s32)row->index||mode!=(s32)row->mode)error=1;return(u8*)tables[mode];}
static int run(void){u32 k,i,j,n;for(k=0;k<sizeof(rows)/sizeof(rows[0]);k++){
 row=&rows[k];calls=error=0;u32 rm=row->rm==0?0:row->rm==1?3:row->rm==2?2:1;u32 mxcsr=0x1F80|(rm<<13);
 __asm__ volatile("ldmxcsr %0"::"m"(mxcsr):"memory");
 for(i=0;i<4;i++)for(j=0;j<lengths[i];j++)region(i)[j]=(u8)(j*29+row->seed*11+90);
 for(i=0;i<8;i++)D_800CC5E8[i].object=0;
 D_800CC5E8[row->index].object=row->objectState?(u8*)&owner:0;owner.category=row->objectState==2?0x100:7;
 for(i=0;i<16;i++)__builtin_memcpy(&values[i],&row->initialValues[i],4);
 for(i=0;i<18;i++)__builtin_memcpy(&tables[i/6][i%6],&row->initialTables[i],4);
 n=0;for(i=0;i<4;i++)for(j=0;j<lengths[i];j++)expected[n++]=region(i)[j];
 for(i=0;i<16;i++)__builtin_memcpy(expected+6560+4*i,&row->expectedValues[i],4);
 for(i=0;i<18;i++)__builtin_memcpy(expected+6624+4*i,&row->expectedTables[i],4);
 f32 *table=tables[row->mode],*first=&values[0],*second=&values[1],*outFirst=row->outputs?&values[4]:0,*outSecond=row->outputs?&values[5]:(f32*)0xBAD00000;
 switch(row->alias){
 case 1:second=first;break;case 2:outFirst=first;outSecond=second;break;
 case 3:outFirst=second;outSecond=first;break;case 4:outFirst=&table[0];outSecond=&table[1];break;
 case 5:first=&table[4];second=&table[2];break;case 6:outFirst=&table[5];outSecond=&table[2];break;
 case 7:outFirst=second;outSecond=&table[4];break;case 8:first=&values[5];second=&values[4];outFirst=&values[4];outSecond=&values[5];break;
 case 9:outFirst=outSecond=first;break;
 }
 f32 *answer=row->root==0?func_15039A78(first,second,outFirst,outSecond,real(row->fallbackX),real(row->fallbackY),(s32)row->index):
 func_15039ED0((s32)row->mode,first,second,outFirst,outSecond,real(row->fallbackX),real(row->fallbackY),(s32)row->index,(s32)(0xA5000000u+row->seed));
 if(answer!=table||calls!=1||error)return 42;
 n=0;for(i=0;i<4;i++)for(j=0;j<lengths[i];j++)if(region(i)[j]!=expected[n++])return 42;
 }return 0;}
void _start(void){int code=run();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
'''

def bodies():
    source=(out/'selected-source.c').read_text()
    view=source.replace('f32 *func_','void*func_');assert len(view)==len(source)
    spans=[function_span(view,fn)for fn in ['func_15039A78','func_15039ED0']]
    return '\n\n'.join(source[a:b]for a,b in spans)

def vectors():
    originals={address:list(struct.unpack('>'+str((out/(fn+'-original.bin')).stat().st_size//4)+'I',(out/(fn+'-original.bin')).read_bytes()))for address,fn in guest.FN.items()}
    cases=guest.corpus()
    for phase,rm,mode,obj in __import__('itertools').product((0,8),range(4),range(3),range(3)):
        cases.append(guest.Case(index=7,mode=mode,object_state=obj,phase=phase,fcsr=rm,x=bits(7.),y=bits(-5.)))
    for boundary in [tuple(bits(v)for v in(10.25,-10.75,20.5,-20.75,.1,.2)),
                     (2,0x80000002,3,0x80000003,1,1)]:
        for rm,delta,mode,obj in __import__('itertools').product(range(4),(-1,0,1),(0,1,2),(0,1,2)):
            x=bits(floating(boundary[0])+floating(boundary[4]));y=bits(floating(boundary[2])+floating(boundary[5]))
            cases.append(guest.Case(x=guest.U(x+delta),y=guest.U(y+delta),bounds=boundary,fcsr=rm,mode=mode,object_state=obj))
    rows=[]
    for entry in(guest.PROVIDER,guest.WRAPPER):
        for c in cases:
            if entry==guest.PROVIDER and c.mode!=0:continue
            if c.mode not in(0,1,2)or c.index not in range(8):continue
            if not all(math.isfinite(floating(v))for v in(c.x,c.y,*c.bounds,c.fallback_x,c.fallback_y)):continue
            memory=guest.fixture(entry,c);m=guest.Oracle(entry,c,originals).run()
            expected=guest.reference(entry,c,memory)
            assert (guest.public(m.memory),m.calls,m.r[2],m.fcsr,m.fp_events)==expected
            init_values=[guest.read(memory,guest.VALUES+4*i)for i in range(16)]
            after_values=[guest.read(m.memory,guest.VALUES+4*i)for i in range(16)]
            init_tables=[];after_tables=[]
            for i in range(18):
                address=guest.TABLE+4*i
                before=guest.read(memory,address)if all(address+j in memory for j in range(4))else bits(.25+i)
                init_tables.append(before)
                after_tables.append(guest.read(m.memory,address)if all(address+j in m.memory for j in range(4))else before)
            scalar=(0 if entry==guest.PROVIDER else 1,c.mode,c.index,c.object_state,int(c.outputs),c.alias,c.seed,c.fcsr&3,c.fallback_x,c.fallback_y)
            rows.append('{'+','.join(str(v)+'u'for v in scalar)+','+','.join('{'+','.join(hex(v)+'u'for v in values)+'}'for values in(init_values,after_values,init_tables,after_tables))+'}')
    declaration='typedef struct {u32 root,mode,index,objectState,outputs,alias,seed,rm,fallbackX,fallbackY;u32 initialValues[16],expectedValues[16],initialTables[18],expectedTables[18];} Row;\n'
    (out/'pair-native-vectors.h').write_text(declaration+'static const Row rows[]={\n'+',\n'.join(rows)+'\n};\n')
    return len(rows)

def command(opt):return native_command(opt)+['-fstrict-aliasing','-fno-inline','-flto','-Werror=lto-type-mismatch','-frounding-math']

def main():
    target_packet.prepare()
    count=vectors();body=bodies()
    (out/'pair-native-types.h').write_text(HEADER)
    harness=HARNESS.replace('static u32 word(const void *p){u32 result;__builtin_memcpy(&result,p,4);return result;}\n','')
    (out/'pair-native-harness.c').write_text('#include "pair-native-types.h"\n#include "pair-native-vectors.h"\n'+harness)
    controls={
      'wrong-object-category':body.replace('!= 0x100','== 0x100'),
      'wrong-object-slot':body.replace('[(u32)index].object','[(u32)index ^ 1U].object'),
      'wrong-category-offset':body.replace('object + 0x2C','object + 0x28'),
      'wrong-first-fallback':body.replace('*first = fallbackFirst','*first = fallbackSecond'),
      'wrong-boundary-inclusion':body.replace('bounds[0] + margin < value','bounds[0] + margin <= value'),
      'wrong-second-margin':body.replace('margin = bounds[5]','margin = bounds[4]'),
      'stale-first-after-output':body.replace('            value = *first;\n            *first =','            *first ='),
      'wrong-second-output':body.replace('*outputSecond = *second','*outputSecond = *first'),
      'wrong-first-clamp':body.replace('value < bounds[1] ? bounds[1]','value < bounds[1] ? bounds[0]'),
      'wrong-pointer-result':body.replace('return bounds;','return bounds + 1;')}
    profiles=[];negatives=[]
    for label,text,opt in [('O0',body,'-O0'),('O2',body,'-O2'),('O3',body,'-O3')]+[(n,t,'-O2')for n,t in controls.items()]:
        if label in controls:assert text!=body,label
        path=out/('pair-native-'+label+'.c');path.write_text('#include "pair-native-types.h"\n'+text+'\n')
        exe=out/('pair-native-'+label)
        result=subprocess.run(command(opt)+[str(path),str(out/'pair-native-harness.c'),'-o',str(exe)],cwd=root,capture_output=True,text=True)
        (out/('pair-native-'+label+'-build.txt')).write_text(result.stdout+result.stderr)
        assert result.returncode==0 and not(result.stdout or result.stderr),(label,result.stderr)
        result=subprocess.run([str(exe)],timeout=30,capture_output=True)
        assert result.returncode==(42 if label in controls else 0),(label,result.returncode)
        (negatives if label in controls else profiles).append(dict(label=label,exit=result.returncode));print(json.dumps(dict(label=label,exit=result.returncode)),flush=True)
    receipt=dict(cases_per_profile=count,profiles=profiles,effective_controls=negatives,SDK32=True,
                 complete_native_public_bytes_per_case=6696,whole_public_bytes_compared_without_hashing=True,
                 typed_float_storage_and_pointer_slot_objects=True,separate_translation_units=True,
                 strict_aliasing_trapping_UBSan_LTO_types=True,all_four_SSE_rounding_modes=True,
                 original_guest_checked_expected_vectors=True,explicit_pointer_results_checked=True,
                 native_domain='finite inputs, modes0/1/2, indices0..7, valid whole-float aliases',
                 source_sha256=hashlib.sha256((out/'selected-source.c').read_bytes()).hexdigest(),
                 source_installed=target_packet.installed(),matching_credit=0)
    (out/'native-pair-probe.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True)
if __name__=='__main__':main()
