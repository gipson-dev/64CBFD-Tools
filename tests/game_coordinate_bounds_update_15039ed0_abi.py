"""Demand specific cross-TU LTO failures for pointer and stack-float ABIs."""
from pathlib import Path
from tools.experiments import game_coordinate_bounds_update_15039ed0_packet as target_packet
import json,subprocess,sys
out=target_packet.OUT;from tools.tests.game_coordinate_bounds_update_15039ed0_native import command, root

def main():
    target_packet.prepare()
    header=(out/'pair-native-types.h').read_text();harness=(out/'pair-native-harness.c').read_text()
    bad_first=header.replace('f32 *func_15039A78(f32 *,','f32 *func_15039A78(f64,')
    bad_return=header.replace('f32 *func_15039ED0(','f64 func_15039ED0(')
    original='f32 *func_15039ED0(s32,f32 *,f32 *,f32 *,f32 *,f32,f32,s32,s32);'
    bad_float=header.replace(original,original.replace('f32,f32,s32,s32);','f32,f64,s32,s32);'))
    controls=[('provider-first-argument',bad_first,harness.replace('func_15039A78(first,','func_15039A78(0.25,'),'func_15039A78'),
              ('wrapper-return',bad_return,harness.replace('func_15039ED0((s32)row->mode','(f32 *)(u32)func_15039ED0((s32)row->mode'),'func_15039ED0'),
              ('wrapper-stack-float',bad_float,harness,'func_15039ED0')]
    rows=[]
    for label,types,body,symbol in controls:
        assert types!=header,label
        types_path=out/('pair-ABI-'+label+'.h');types_path.write_text(types)
        path=out/('pair-ABI-'+label+'.c');path.write_text(body.replace('#include "pair-native-types.h"','#include "'+types_path.name+'"'))
        result=subprocess.run(command('-O2')+[str(out/'pair-native-O2.c'),str(path),'-o',str(out/('pair-ABI-'+label))],cwd=root,capture_output=True,text=True)
        (out/('pair-ABI-'+label+'-build.txt')).write_text(result.stdout+result.stderr)
        assert result.returncode!=0 and 'lto-type-mismatch'in result.stderr and symbol in result.stderr,(label,result.returncode,result.stderr)
        rows.append(dict(control=label,symbol=symbol,specific_LTO_type_rejection=True))
    q=dict(effective_controls=rows,source_installed=target_packet.installed(),matching_credit=0)
    (out/'native-pair-ABI.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)

if __name__=='__main__':main()
