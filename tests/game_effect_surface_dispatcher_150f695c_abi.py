"""Reject incompatible native declarations at LTO, rather than accepting word size."""
from pathlib import Path
from tools.experiments import game_effect_surface_dispatcher_150f695c_packet as target_packet
import json,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.test_game_projected_packet_draw import native_command
def main():
 target_packet.prepare()
 header=(O/'native-types.h').read_text();harness=(O/'native-harness.c').read_text();reports=[]
 for label,wrong,body,symbol in[
  ('wrong-callback-time-double',header.replace('void func_150F695C(f32*,f32*,f32*,f32*,f32,','void func_150F695C(f32*,f32*,f32*,f32*,f64,'),harness,'func_150F695C'),
  ('wrong-surface-address-pointer',header.replace('f32, f32, u8, s32, u8, u8, u8, s32);','f32, f32, u8, void *, u8, u8, u8, s32);'),harness.replace('u8 mode,s32 addressWord,','u8 mode,void *addressWord,'),'func_151D9014')]:
  assert wrong!=header;h=O/(label+'-types.h');h.write_text(wrong);p=O/(label+'-harness.c');p.write_text(body.replace('#include "native-types.h"','#include "'+h.name+'"'))
  q=subprocess.run(native_command('-O2')+['-flto','-Werror=lto-type-mismatch','-fstrict-aliasing',str(O/'native-O2.c'),str(p),'-o',str(O/(label+'-negative'))],cwd=R,capture_output=True,text=True)
  (O/(label+'-build.txt')).write_text(q.stdout+q.stderr);assert q.returncode!=0 and'lto-type-mismatch'in q.stderr and symbol in q.stderr,(label,q.stderr);reports.append(dict(control=label,rejected_by_LTO_type_check=True,symbol=symbol))
 (O/'native-ABI-negative.json').write_text(json.dumps(dict(effective_controls=reports,source_installed=target_packet.installed(),matching_credit=0),indent=2)+'\n');print(json.dumps(reports),flush=True)

if __name__=="__main__":main()
