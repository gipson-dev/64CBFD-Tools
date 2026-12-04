"""Actual local record/output view and the existing eleven-word caller ABI."""
import json,re
from tools.experiments import game_sequence_event_search_15023bb0_match as p
from tools.tests.test_game_projected_packet_draw import native_command
TEXT=(p.O/'selected-source.c').read_text();HEADER='#include <ultra64.h>\n'
for name in ('SequenceSearchRecord50D80','SequenceEvent49D30'):
    typedef=next(m.group(0) for m in re.finditer(r'typedef struct \{[^}]*\}\s*'+name+r';',TEXT,re.S));HEADER+=typedef+'\n'
    if name=='SequenceEvent49D30':
        other=(p.B/'conker/src/game/generated_49D30.c').read_text();caller=next(m.group(0) for m in re.finditer(r'typedef struct \{[^}]*\}\s*'+name+r';',other,re.S));assert typedef==caller
HEADER+='extern SequenceSearchRecord50D80 *D_800C3688[2][30];\nextern u16 *D_800C35D8[2];\nextern s32 D_800C3640[2];\n'
PROTO='s32 func_15023BB0(u8*,s32,s32,SequenceEvent49D30**,s32,s32,s32,s32,s32,s32,s32);\n'
def body():a,b=p.function_span(TEXT,p.FN);return TEXT[a:b]+'\n'
def main():
    pins=['sizeof(s8)==1','sizeof(u8)==1','sizeof(s16)==2','sizeof(u16)==2','sizeof(s32)==4','sizeof(void*)==4','sizeof(SequenceSearchRecord50D80)==8','sizeof(SequenceEvent49D30)==8','(u32)&((SequenceSearchRecord50D80*)0)->delta==1','(u32)&((SequenceSearchRecord50D80*)0)->value==2','(u32)&((SequenceSearchRecord50D80*)0)->filter4==4','(u32)&((SequenceSearchRecord50D80*)0)->filter5==5','(u32)&((SequenceEvent49D30*)0)->colorIndex==5','(u32)&((SequenceEvent49D30*)0)->mode==6','sizeof(D_800C3688[0])==120','(s8)0x80==-128','(s16)0x8000==-32768','(u8)255==255']
    src=HEADER+PROTO+'typedef s32(*Signature)(u8*,s32,s32,SequenceEvent49D30**,s32,s32,s32,s32,s32,s32,s32);\nSignature checked=func_15023BB0;\nvoid pins(void){\n'+''.join('switch(0){case 0:case (('+pin+')?1:0):break;}\n' for pin in pins)+'}\n'
    commands=json.loads((p.O/'actual-dual-before-commands.json').read_bytes());cc=next(row for row in commands if row[0]=='../ido/ido5.3_recomp/cc');cc=cc[:cc.index('-o')];results=[]
    for name,cmd,cwd in [('ido',cc,p.C),('native',native_command('-O2')+['-c'],p.R)]:
        for bad in (False,True):
            label='sdk-'+name+('-bad-width' if bad else '');path=p.O/(label+'.c');path.write_bytes((src.replace('sizeof(s16)==2','sizeof(s16)==4') if bad else src).encode())
            args=cmd+['-o',path.with_suffix('.o').relative_to(p.C).as_posix(),path.relative_to(p.C).as_posix()] if name=='ido' else cmd+['-o',str(path.with_suffix('.o')),str(path)]
            q=p.subprocess.run(args,cwd=cwd,capture_output=True,text=True);(p.O/(label+'-compile.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode!=0 if bad else q.returncode==0 and not q.stderr,(label,q.stderr[-2500:]);results.append(dict(compiler=name,bad_width=bad,exit=q.returncode))
    report=dict(function=p.FN,pins=len(pins),signature='s32(u8*,s32,s32,SequenceEvent49D30**,s32,s32,s32,s32,s32,s32,s32)',argument_words=11,caller_output_typedef_identical=True,record_bytes=8,slot_capacity=2,index_capacity=30,wrong_width_controls=2,results=results,source_installed=False,matching_credit=0)
    (p.O/'sdk-layout.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
