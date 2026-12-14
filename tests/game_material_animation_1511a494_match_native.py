"""Exercise C table search, actual index helper, packed state and bounded providers on SDK32."""
from tools.tests.game_material_animation_1511a494_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
N=O/'native-v44'
H='''#include <ultra64.h>
extern s32 D_800BE9F0;
s32 func_1511A410(s8*,s32*);
void func_1511A494(u8*,s32*,s32*);
'''
D=r'''
typedef struct { u8 reserved[28];s8 *commands;u8 gap[52];u16 material;u8 pad[42];s32 first,animation; } Record;
_Static_assert(sizeof(Record)==136 && __builtin_offsetof(Record,first)==128 && __builtin_offsetof(Record,material)==84,"record");
_Static_assert(sizeof(MaterialAnimationEntry1511A494)==12 && __builtin_offsetof(MaterialAnimationEntry1511A494,bounce)==8,"entry");
static Record rec;
static s8 cmds[40];
s32 D_800BE9F0;
static u32 idWanted,priorityWanted,paletteWanted,stage;
__attribute__((noreturn)) static void stop(int status){
    __asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");
    __builtin_unreachable();
}
u32 func_1510D0EC(s32 id,s32 *extent,s32 priority,s32 retain){
    if (stage || (u32)id!=idWanted || (u32)priority!=priorityWanted || retain || !extent) stop(42);
    stage=1;
    *extent=0x48;
    return 0xffffffecU;
}
void func_1510D874(s32 record,s32 address,s32 palette,s32 bank,s32 paletteBank){
    if(stage!=1 || record!=(s32)&rec || (u32)address!=0xffffffecU || (u32)palette!=paletteWanted || bank!=4 || paletteBank!=5) stop(42);
    stage=2;
}
void _start(void){
    unsigned i;
    for(i=0;i<sizeof(vectors)/sizeof(vectors[0]);++i){
        const u32 *v=vectors[i];
        D_800BE9F0=v[0];rec.material=v[1];rec.first=v[2];rec.animation=v[3];
        cmds[8]=v[4]?-3:1;cmds[24]=v[4]==2?-3:1;cmds[32]=-33;rec.commands=cmds;
        idWanted=v[5];priorityWanted=v[6];paletteWanted=v[7];stage=0;
        func_1511A494((u8*)&rec,&rec.first,&rec.animation);
        if(stage!=v[8] || (u32)rec.first!=v[9] || (u32)rec.animation!=v[10])stop(42);
    }
    stop(0);
}
'''
def main():
    dest=O/'native-v44.json'
    assert not dest.exists()
    N.mkdir(exist_ok=True)
    body=(O/(LABEL+'-body.c')).read_text()
    src=(O/'selected-v40.c').read_text()
    assert body.rstrip() in src
    helper=src[src.index('s32 func_1511A410(s8 *records'):src.index('typedef struct {',src.index('s32 func_1511A410(s8 *records'))]
    table=body[:body.index('extern MaterialAnimationEntry')]
    bindings=''.join('static s32 ids%d[]={%s};\n'%(i,','.join(map(str,r['resource_ids'])))for i,r in enumerate(ROWS))
    bindings+='MaterialAnimationEntry1511A494 D_80089324[24] __attribute__((used))={\n'
    for i,r in enumerate(ROWS):
        bindings+='  {ids%d,%d,%d,%d,%d,%d,{0}},\n'%(i,r['count'],r['material'],r['category'],r['period'],r['bounce'])
    bindings+='};\n__asm__(".globl D_80089444\\n.set D_80089444, D_80089324+288");\n'
    vec=[]
    for c in vectors():
        if c.alias or c.mode or c.wild:continue
        a,b,params=expected(c)
        r=ROWS[c.row]
        idx,priority,second=params or (0,0,0)
        vec.append([U(r['category'] if c.row>=0 else -1),0x8000|r['material'],c.packed,c.step,c.tags,idx,priority,20 if second else 0,2 if params else 0,a,b])
    data='static const u32 vectors[][11]={\n'+''.join('{'+','.join('0x%xU'%x for x in row)+'},\n' for row in vec)+'};\n'
    (N/'driver.c').write_text(H+table+bindings+data+D)
    (N/'index.c').write_text(H+helper)
    changes={'positive':None,'mask':('material |= 0x8000','material |= 0x4000'),'period':('phase = selected->period;', 'phase = 0;'),'priority':('0x3B) ? 3', '0x3A) ? 3'),'palette':('- 0x20U','- 0x10U'),'direction':('direction = -1;', 'direction = 1;'),'command':('secondIndex << 16','secondIndex << 15')}
    results=[]
    for name,change in changes.items():
        source=N/(name+'.c')
        if change:assert body.count(change[0])==1
        source.write_text(H+(body.replace(*change) if change else body))
        for opt in ('-O0','-O2','-O3'):
            exe=N/(name+opt+'.exe')
            flags=native_command(opt)+['-fstrict-aliasing','-Werror=lto-type-mismatch','-fno-builtin']+(['-flto']if opt!='-O0'else[])
            q=subprocess.run(flags+[str(source),str(N/'index.c'),str(N/'driver.c'),'-o',str(exe)],cwd=R,capture_output=True,text=True)
            exe.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert not q.returncode and not(q.stdout or q.stderr),(name,opt,q.stderr)
            q=subprocess.run([str(exe)],capture_output=True,timeout=15)
            assert q.returncode==(42 if change else 0),(name,opt,q.returncode)
            results.append([name,opt,q.returncode])
    report=dict(passed=True,SDK32=True,strict_aliasing=True,UBSan_trap=True,actual_index_helper_C=True,defined_extent_only=True,vectors=len(vec),positive_entries=len(vec)*3,effective_C_controls=18,results=results,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(report)
if __name__=='__main__':main()
