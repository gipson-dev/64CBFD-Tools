"""Reject incompatible callback and provider signatures in separate LTO units."""
from pathlib import Path
from tools.experiments import game_linked_attachments_update_150f6178_packet as target_packet
import json,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.test_game_projected_packet_draw import native_command
def main():
 target_packet.prepare()
 header=(O/'native-types.h').read_text();harness=(O/'native-harness.c').read_text();reports=[]
 cases=[('wrong-callback-double',header.replace('void func_150F6178(struct260 *);','void func_150F6178(f64);'),harness.replace('func_150F6178(&root.record.header);','func_150F6178(0.25);'),'func_150F6178'),('wrong-helper-count-double',header.replace('void func_15145EA4(struct17 **, struct17 **, u8 *, s32);','void func_15145EA4(struct17 **, struct17 **, u8 *, f64);'),harness.replace('u8 *matrix,s32 count)','u8 *matrix,f64 count)'),'func_15145EA4')]
 for label,wrong,body,symbol in cases:
  assert wrong!=header and body!=harness;h=O/(label+'-types.h');h.write_text(wrong);p=O/(label+'-harness.c');p.write_text(body.replace('#include "native-types.h"','#include "'+h.name+'"'))
  q=subprocess.run(native_command('-O2')+['-flto','-Werror=lto-type-mismatch','-fstrict-aliasing',str(O/'native-O2.c'),str(p),'-o',str(O/(label+'-negative'))],cwd=R,capture_output=True,text=True);(O/(label+'-build.txt')).write_text(q.stdout+q.stderr);assert q.returncode!=0 and'lto-type-mismatch'in q.stderr and symbol in q.stderr,(label,q.stderr);reports.append(dict(control=label,rejected_by_LTO_type_check=True,symbol=symbol))
 (O/'native-ABI-negative.json').write_text(json.dumps(dict(effective_controls=reports,source_installed=target_packet.installed(),matching_credit=0),indent=2)+'\n');print(json.dumps(reports),flush=True)
if __name__=='__main__':main()
