"""Require specific cross-TU LTO failures for incompatible callback ABIs."""
from pathlib import Path
from tools.experiments import game_state_command_update_150f5a54_packet as target_packet
import json,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;from tools.tests.game_state_command_update_150f5a54_native import command
def main():
 target_packet.prepare()
 header=(O/'native-types.h').read_text();harness=(O/'native-harness.c').read_text();reports=[]
 cases=[('wrong-second-argument',header.replace('s32 func_150F5A54(u8 *, u8 *);','s32 func_150F5A54(u8 *, f64);'),harness.replace('(*callback)(u8 *,u8 *)','(*callback)(u8 *,f64)').replace('callback(r->present?(u8*)&node:0,(u8*)&actor)','callback(r->present?(u8*)&node:0,0.25)')),
 ('wrong-return-type',header.replace('s32 func_150F5A54(u8 *, u8 *);','f64 func_150F5A54(u8 *, u8 *);'),harness.replace('static s32 (*callback)','static f64 (*callback)'))]
 for label,wrong,body in cases:
  assert wrong!=header and body!=harness
  h=O/(label+'-types.h');h.write_text(wrong);p=O/(label+'-harness.c');p.write_text(body.replace('#include "native-types.h"','#include "'+h.name+'"'))
  q=subprocess.run(command('-O2')+[str(O/'native-O2.c'),str(p),'-o',str(O/(label+'-negative'))],cwd=R,capture_output=True,text=True)
  (O/(label+'-build.txt')).write_text(q.stdout+q.stderr)
  assert q.returncode!=0 and 'lto-type-mismatch'in q.stderr and'func_150F5A54'in q.stderr,(label,q.stderr)
  reports.append(dict(control=label,rejected_by_LTO_type_check=True,symbol='func_150F5A54'))
 (O/'native-ABI-negative.json').write_text(json.dumps(dict(effective_controls=reports,source_installed=target_packet.installed(),matching_credit=0),indent=2)+'\n');print(json.dumps(reports),flush=True)
if __name__=='__main__':main()
