"""Actual source types and a one-word void cleanup/free ABI on IDO/native32."""
import json,re
from tools.experiments import game_sequence_resource_cleanup_1501e540_match as p
from tools.tests.test_game_projected_packet_draw import native_command
HEADER='#include <ultra64.h>\n'
text=(p.O/'selected-source.c').read_text()
for name in ('SequenceHeader49D30','SequenceDescriptor49D30','SequenceRuntime49D30'):
    HEADER+=next(m.group(0) for m in re.finditer(r'typedef struct \{[^}]*\}\s*'+name+r';',text,re.S))+'\n'
HEADER+='''extern s32 D_800C3668[2];
extern SequenceRuntime49D30 *D_800C3A50[2];
extern u8 *D_800C3958[2], *D_800C3960[2][30];
extern u16 *D_800C35C8[2], *D_800C35D0[2], *D_800C35D8[2];
extern u8 **D_800C35E0[2];
extern void *D_800C3D50;
void func_10004074(void *);
'''
PROTO='void func_1501E540(s32);\n'
def body():
    a,b=p.function_span(text,p.FN);return text[a:b]+'\n'
def main():
    pins=['sizeof(u16)==2','sizeof(s32)==4','sizeof(void*)==4','sizeof(SequenceHeader49D30)==8','sizeof(SequenceDescriptor49D30)==8','sizeof(SequenceRuntime49D30)==64','__builtin_offsetof(SequenceRuntime49D30,items)==4','__builtin_offsetof(SequenceRuntime49D30,scratch)==56','sizeof(D_800C3960[0])==120','sizeof(D_800C3668)==8','(u16)0xffff==65535']
    # IDO lacks builtin offsetof; constant pointer member offsets are accepted.
    pins=[s.replace('__builtin_offsetof(SequenceRuntime49D30,items)','(u32)&((SequenceRuntime49D30*)0)->items').replace('__builtin_offsetof(SequenceRuntime49D30,scratch)','(u32)&((SequenceRuntime49D30*)0)->scratch') for s in pins]
    source=HEADER+PROTO+'typedef void (*CleanupSignature)(s32);\nCleanupSignature checked = func_1501E540;\nvoid (*free_checked)(void*) = func_10004074;\nvoid pins(void){\n'+''.join('switch(0){case 0:case (('+expr+')?1:0):break;}\n' for expr in pins)+'}\n'
    rows=json.loads((p.O/'actual-three-before-commands.json').read_bytes());cc=next(row for row in rows if row[0]=='../ido/ido5.3_recomp/cc');cc=cc[:cc.index('-o')];results=[]
    for name,cmd,cwd in [('ido',cc,p.C),('native',native_command('-O2')+['-c'],p.R)]:
        for bad in (False,True):
            label='sdk-'+name+('-bad-width' if bad else '');path=p.O/(label+'.c');path.write_bytes((source.replace('sizeof(u16)==2','sizeof(u16)==4') if bad else source).encode())
            args=cmd+['-o',path.with_suffix('.o').relative_to(p.C).as_posix(),path.relative_to(p.C).as_posix()] if name=='ido' else cmd+['-o',str(path.with_suffix('.o')),str(path)]
            q=p.subprocess.run(args,cwd=cwd,capture_output=True,text=True);(p.O/(label+'-compile.log')).write_bytes((q.stdout+q.stderr).encode())
            assert q.returncode!=0 if bad else q.returncode==0 and not q.stderr,(label,q.stderr[-2500:]);results.append(dict(compiler=name,bad_width=bad,exit=q.returncode))
    report=dict(function=p.FN,pins=len(pins),signature='void(s32)',free_signature='void(void*)',valid_native_slots=[0,1],inline_row_capacity=30,descriptor_bytes=64,results=results,wrong_width_controls=2,source_installed=False,matching_credit=0)
    (p.O/'sdk-layout.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
