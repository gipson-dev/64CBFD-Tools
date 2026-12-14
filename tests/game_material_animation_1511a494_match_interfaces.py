"""Compile all three typed C consumers and check the original helpers' prototypes."""
from tools.tests.game_material_animation_1511a494_match_qualify import *
from tools.tests.test_game_projected_packet_draw import native_command
def main():
    dest=O/'interfaces-v47.json'
    assert not dest.exists()
    src=(O/'selected-v40.c').read_text()
    providers=(B/'conker/src/game/generated_139FC0.c').read_text()
    for sig in ('u32 func_1510D0EC(s32 id, s32 *extent, s32 priority, s32 retain)', 'void func_1510D874(s32 arg0, s32 arg1, s32 arg2, s32 arg3, s32 arg4)'):
        assert sig+' {' in providers
    begin=src.index('s32 func_1511A410(s8 *records')
    body=src[begin:src.index('void func_1511A7C0(',begin)]
    k=src.index('} CosineHeightRecord;')
    cosine=src[src.rindex('typedef struct {',0,k):k+len('} CosineHeightRecord;')]
    uv=src[src.index('s32 allocate_memory(',src.index('s32 func_1511D394()')):src.index('extern f64 D_800A3208;')]
    header='''#include <ultra64.h>
extern s32 D_800BE9F0, D_800BE9E4;
extern u8 D_800BE9C0, D_800C35EA;
extern u8 *D_800DBEF4;
void func_15116110(u8*);
s32 func_15022B08(s32, s32);
f32 func_15048A40(u8);
'''+cosine+'\nvoid func_151162D4(CosineHeightRecord*);\n'
    assertions=['__builtin_types_compatible_p(__typeof__(%s),%s)'%(fn,t) for fn,t in
        [(FN,'void(u8*,s32*,s32*)'),('func_1511A410','s32(s8*,s32*)'),('func_1510D0EC','u32(s32,s32*,s32,s32)'),('func_1510D874','void(s32,s32,s32,s32,s32)')]]
    for type_name,sz,fields in [('MaterialAnimationEntry1511A494',12,dict(resources=0,frameCount=4,material=5,category=6,period=7,bounce=8)),('VertexUVOffsetState1511D7BC',12,dict(coordinates=0,material=4,animation=8))]:
        assertions.append('sizeof(%s)==%d'%(type_name,sz))
        assertions.extend('__builtin_offsetof(%s,%s)==%d'%(type_name,k,v)for k,v in fields.items())
    for n,cond in enumerate([None,*assertions]):
        lines=['_Static_assert(%s(%s),"sdk%d");'%('!' if a==cond else '',a,i)for i,a in enumerate(assertions)]
        f=O/('sdk-v47-%d.c'%n)
        f.write_text(header+body+uv+'\n'.join(lines)+'\n')
        cmd=native_command('-O2')+['-fsyntax-only',str(f)]
        q=subprocess.run(cmd,cwd=R,capture_output=True,text=True)
        if cond is None:assert q.returncode==0 and not q.stderr,q.stderr
        else:assert q.returncode and 'static assertion failed' in q.stderr and ('sdk%d'%(n-1)) in q.stderr,q.stderr
    row=dict(passed=True,typed_C_callers=3,SDK32_positive=1,effective_abi_controls=len(assertions),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row)
if __name__=='__main__':main()
