"""Real SDK descriptor fields and four-word interface in IDO and native32."""
import json,subprocess
from tools.experiments import game_directional_menu_records_150b7220_match as p
from tools.tests.test_game_projected_packet_draw import native_command
def parts():
    source=(p.O/'selected-source.c').read_text();end=source.index('} MenuRecordDescriptorE4070;')+len('} MenuRecordDescriptorE4070;');start=source.rfind('typedef struct {',0,end)
    lo,hi=p.function_span(source,p.FN);return source[start:end],source[lo:hi]
def main():
    typ,body=parts();pins=[('ptr32','sizeof(void*)==4'),('word32','sizeof(s32)==4'),('float32','sizeof(f32)==4'),('descriptor60','sizeof(MenuRecordDescriptorE4070)==60')]
    fields=[('asset',0,4),('secondaryAsset',4,4),('field08',8,4),('field0C',12,4),('field10',16,4),('field14',20,2),('field16',22,2),('field18',24,2),('reserved1A',26,2),('field1C',28,4),('field20',32,4)]+[(f'field{off:02X}',off,2) for off in range(36,48,2)]+[(f'field{off:02X}',off,1) for off in range(48,58)]+[('reserved3A',58,2)]
    pins += [(name,f'OFF(MenuRecordDescriptorE4070,{name})=={off} && sizeof(((MenuRecordDescriptorE4070*)0)->{name})=={width}') for name,off,width in fields]
    prefix='#include <ultra64.h>\n'+typ+'\nvoid func_150B7220(s32,s32,s32,s32);\nvoid (*descriptor_prototype_pin)(s32,s32,s32,s32)=func_150B7220;\n'
    checks='void descriptor_layout_pins(void) {\n'+''.join('switch (0) { case 0: case (('+expr+')?1:0): break; }\n' for name,expr in pins)+'}\n'
    commands=json.loads((p.O/'actual-before-commands.json').read_bytes());cc=commands[0];assert cc[-2].endswith('.o.compact');cc=cc[:-3]
    results=[]
    for kind in ('IDO','native32'):
        off='#define OFF(T,M) ((u32)&((T*)0)->M)\n' if kind=='IDO' else '#define OFF(T,M) __builtin_offsetof(T,M)\n'
        for bad in (False,True):
            name='sdk-'+kind+('-wrong' if bad else '');f=p.O/(name+'.c');obj=p.O/(name+'.o');text=prefix+off+checks
            if bad:text=text.replace('OFF(MenuRecordDescriptorE4070,field39)==57','OFF(MenuRecordDescriptorE4070,field39)==58')
            f.write_bytes(text.encode());args=cc+['-o',obj.relative_to(p.C).as_posix(),f.relative_to(p.C).as_posix()] if kind=='IDO' else native_command('-O2')+['-c',str(f),'-o',str(obj)]
            q=subprocess.run(args,cwd=p.C if kind=='IDO' else p.R,capture_output=True,text=True);(p.O/(name+'.log')).write_bytes((q.stdout+q.stderr).encode());assert (q.returncode!=0)==bad,(name,q.returncode,q.stderr[-1600:])
            if bad:assert 'case' in q.stderr.lower(),q.stderr
            results.append(dict(label=name,exit=q.returncode,command=args,source_sha256=p.sha(f)))
    report=dict(function=p.FN,pins=len(pins),compilers=2,effective_wrong_flag_offset_controls=2,four_s32_argument_void_prototype_checked=True,checks=results,source_installed=False,matching_credit=0)
    (p.O/'sdk-layout.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps({k:v for k,v in report.items() if k!='checks'}),flush=True)
if __name__=='__main__':main()
