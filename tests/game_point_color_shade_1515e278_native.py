from tools.experiments import game_point_color_shade_1515e278_packet as target_packet
"""SDK32 C bodies, declared word objects, ordered aliases and independent integer math."""
import hashlib,json,re,subprocess
from tools.experiments import game_point_color_shade_1515e278_compile as r
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

def function(text,name,kind='void'):
    hit=re.search(r'^'+re.escape(kind)+r'\s+'+name+r'\([^;]*?\)\s*\{',text,re.M)
    assert hit,name
    return text[hit.start():text.index('\n}',hit.end())+2]

def bodies():
    text=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'selected-source.c').read_text()
    return function(text,r.FN),function(text,'func_1515E43C')

HEADER=r'''#include <ultra64.h>
#include "structs.h"
typedef struct LinkedNode { struct LinkedNode *next; u8 data[0x30]; } LinkedNode;
typedef char ABI[(sizeof(void*)==4 && sizeof(LinkedNode)==0x34 && sizeof(u32)==4)?1:-1];
static u8 colors[64], result[32];
static u32 records[2][16];
static u8 wantedColors[64], wantedRecords[2][64], wantedResult[32];
/* These are fixed subobjects of the retail color block. Bind its end marker
 * to byte3 of the same declared native object, preserving the measured aliases. */
#define D_800DCD20 colors
#define D_800DCD23 colors[3]
#define D_800DCD24 (colors+4)
#define D_800DCD28 (colors+8)
#define D_800DCD3C colors[28]
#define D_800DCD3D colors[29]
static LinkedNode nodes[2];
LinkedNode *D_800DCD80, *D_800DCD84;
static u8 *actualRgb,*wantedRgb;
static u32 seed,alias,shadeClass,enabled,firstAnswer,secondAnswer,mutation;
static u32 expectedCoords[3],expectedMask;
static int stage,error;
static const u32 palette[]={0,0xFFFFFFFFu,0x00010203u,0x80FF00FFu,0x7F010500u,0x010080FEu};
static u32 load(const u8 *p){u32 n;__builtin_memcpy(&n,p,4);return n;}
static void save(u8 *p,u32 n){__builtin_memcpy(p,&n,4);}
static int equal(const u8 *a,const u8 *b,u32 n){u32 i;for(i=0;i<n;i++)if(a[i]!=b[i])return 0;return 1;}
static u8 *rgb(int real,u32 which){
 u8 *g=real?colors:wantedColors;u8 *a=real?(u8*)records[0]:wantedRecords[0];u8 *b=real?(u8*)records[1]:wantedRecords[1];u8 *o=real?result:wantedResult;
 switch(which){case 0:return o;case 1:return o+1;case 2:return g;case 3:return g+1;case 4:return a+24;case 5:return a+25;case 6:return b+28;case 7:return g+4;default:return g+7;}
}
static void mutate(int real,u32 which){
 u32 i;u8 *g=real?colors:wantedColors;u8 *a=real?(u8*)records[0]:wantedRecords[0];u8 *b=real?(u8*)records[1]:wantedRecords[1];u8 *p=real?actualRgb:wantedRgb;
 if(!(mutation&(1u<<which)))return;
 save(a+24,palette[(seed+which+1)%6]);save(b+28,palette[(seed+which+3)%6]);
 for(i=0;i<3;i++){g[i]=(u8)(0x31+i*37+which*19);g[4+i]=(u8)(0xF1-i*41);g[8+i]=(u8)(0x80+i*59);}
 g[28]=(u8)(which?255:1);g[29]=(u8)(which?0:128);
 p[0]^=(u8)(0x55+which);p[2]^=(u8)(0xAA-which);
 if(real){D_800DCD84=&nodes[which];if(!which)D_800DCD80=&nodes[1];}
}
u8 *func_1515EB84(s32 x,s32 y,s32 z,s32 mask,LinkedNode *head){
 u32 which=(u32)stage++;u32 answer=which?secondAnswer:firstAnswer;
 if(which>1||(u32)x!=expectedCoords[0]||(u32)y!=expectedCoords[1]||(u32)z!=expectedCoords[2]||(u32)mask!=(which?0:expectedMask)||head!=(which?((mutation&1)?&nodes[0]:&nodes[1]):&nodes[0]))error=1;
 mutate(1,which);return answer?(u8*)records[answer-1]:0;
}
'''

HARNESS=r'''
static void expected(void){
 u32 j,v,p,q,fa,fb,total;u8 primary[3],secondary[3],a,b;u8 *record;
 mutate(0,0);record=firstAnswer?wantedRecords[firstAnswer-1]:0;
 if(record){for(j=0;j<3;j++)wantedRgb[j]=(u8)(load(record+24)>>(8*j));}
 else{for(j=0;j<3;j++)wantedRgb[j]=(u8)((wantedColors[j]*(4-shadeClass))/4);}
 if(!enabled)return;
 mutate(0,1);record=secondAnswer?wantedRecords[secondAnswer-1]:0;
 if(record){p=load(record+24);q=load(record+28);for(j=0;j<3;j++){primary[j]=(u8)(p>>(8*j));secondary[j]=(u8)(q>>(8*j));}a=(u8)(q>>24);b=(u8)(p>>24);}
 else{for(j=0;j<3;j++){primary[j]=wantedColors[4+j];secondary[j]=wantedColors[8+j];}a=wantedColors[28];b=wantedColors[29];}
 for(j=0;j<3;j++){
  v=wantedRgb[j];
  /* Independent weighted-average identity and ceil subtraction for 7/8. */
  fa=(v*(256-a)+255*a)/256;fb=(v*(256-b)+255*b)/256;
  p=primary[j]*fa/256;q=secondary[j]*fb/256;total=p-(p+7)/8+q;
  wantedRgb[j]=(u8)(total>255?255:total);
 }
}
static void initialize(void){
 u32 i,j;static const u32 coords[]={0,0xFFFFFFFFu,0x80000000u,0x7FFFFFFFu,0x12345678u,0x87654321u};
 static const u32 masks[]={0,1,0x80,0xFF,0xFFFFFFFFu};static const u8 alphas[]={0,1,128,255};
 for(i=0;i<64;i++){colors[i]=(u8)(i*29+seed*17+91);for(j=0;j<2;j++)records[j][i/4]=0x01020304u*(i+j+seed+1);}
 records[0][6]=palette[seed%6];records[0][7]=palette[(seed+1)%6];records[1][6]=palette[(seed+2)%6];records[1][7]=palette[(seed+3)%6];
 colors[0]=0;colors[1]=127;colors[2]=255;colors[28]=alphas[seed%4];colors[29]=alphas[(seed+1)%4];
 for(i=0;i<32;i++)result[i]=(u8)(i*43+seed*23+19);
 for(i=0;i<64;i++){wantedColors[i]=colors[i];for(j=0;j<2;j++)wantedRecords[j][i]=((u8*)records[j])[i];}
 for(i=0;i<32;i++)wantedResult[i]=result[i];
 for(i=0;i<3;i++)expectedCoords[i]=coords[(seed+i)%6];expectedMask=masks[seed%5];
 firstAnswer=seed%3;secondAnswer=seed/3%3;mutation=seed/9%4;
 D_800DCD80=&nodes[0];D_800DCD84=&nodes[1];actualRgb=rgb(1,alias);wantedRgb=rgb(0,alias);stage=error=0;
}
int run(void){
 for(seed=0;seed<64;seed++)for(alias=0;alias<9;alias++)for(shadeClass=0;shadeClass<4;shadeClass++)for(enabled=0;enabled<2;enabled++){
  initialize();expected();
  func_1515E278((s32)expectedCoords[0],(s32)expectedCoords[1],(s32)expectedCoords[2],(s32)expectedMask,actualRgb,(s32)(0xDEAD001Fu|(shadeClass<<5)),enabled?0x80000010u:0xA500000Fu);
  if(error)return 1;if(stage!=(enabled?2:1))return 3;
  if(!equal(colors,wantedColors,64)||!equal((u8*)records[0],wantedRecords[0],64)||!equal((u8*)records[1],wantedRecords[1],64)||!equal(result,wantedResult,32))return 2;
 }
 return 0;
}
'''

def main():
    target_packet.prepare()
    selected,helper=bodies();variants=[('selected-'+o[1:],selected,o,True)for o in('-O0','-O2','-O3')]
    for name,old,new in [
        ('wrong-first-mask','func_1515EB84(x, y, z, mask, D_800DCD80)','func_1515EB84(x, y, z, 0, D_800DCD80)'),
        ('wrong-first-head','mask, D_800DCD80','mask, D_800DCD84'),
        ('wrong-shade-class','(u32)shade >> 5','(u32)shade >> 4'),
        ('wrong-effect-bit','options & 0x10','options & 0x08'),
        ('wrong-primary-alpha','(255 - *output) * primaryExtra','(255 - *output) * secondaryExtra'),
        ('wrong-factor-rounding','* secondaryExtra) >> 8','* secondaryExtra) >> 7'),
        ('wrong-seven-eighths','temporary[i] * 7','temporary[i] * 6'),
        ('wrong-clamp','value = 255;','value = 254;'),
    ]:
        assert selected.count(old)==1,(name,old);variants.append((name,selected.replace(old,new),'-O2',False))
    cached=selected.replace('    if (record != 0) {\n        output = rgb;','    if (record != 0) {\n        u32 packed = *(u32 *)(record + 0x18);\n        output = rgb;').replace('(*(u32 *)(record + 0x18))','packed').replace('(*(u32 *)(record + 0x18) >>','(packed >>')
    assert cached!=selected;variants.append(('cached-base-record-word',cached,'-O2',False))
    results=[]
    for name,body,opt,valid in variants:
        path=r.O/('replay-native-'+name+'.c');exe=path.with_suffix('');path.write_text(HEADER+'\n'+helper+'\n'+body+'\n'+HARNESS+'\n'+START)
        command=native_command(opt)+['-fstrict-aliasing','-fno-inline','-fno-builtin','-Wno-unused-variable','-o',str(exe),str(path)]
        q=subprocess.run(command,cwd=r.R,capture_output=True,text=True);(r.O/('replay-native-'+name+'.compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(name,q.stderr)
        run=subprocess.run([str(exe)],cwd=r.R,capture_output=True);assert(run.returncode==0)==valid and run.returncode in(0,1,2,3),(name,run.returncode,run.stderr)
        results.append(dict(name=name,profile=opt,valid=valid,exit=run.returncode))
    q=dict(cases_per_profile=64*9*4*2,profiles=3,executions=3*64*9*4*2,effective_source_controls=9,actual_body_SHA256=hashlib.sha256(selected.encode()).hexdigest(),actual_helper_body_SHA256=hashlib.sha256(helper.encode()).hexdigest(),actual_C_color_helper_connected=True,record_lookup_is_typed_bounded_provider=True,full_SDK32_types=True,declared_u32_record_objects_and_char_color_blocks=True,all224_public_object_bytes_compared_per_case=True,strict_aliasing_no_inline_UBSan_traps=True,all_four_shade_classes_and_enabled_disabled_paths=True,live_packed_record_and_global_output_aliases=True,native_fixed_color_end_marker_binding='byte3 of the same declared color object; matches measured D_800DCD23=D_800DCD20+3',scope='Defined native objects and finite integer operations; private incoming-home/stack aliases are guest-only',results=results,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-native-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
    return q
