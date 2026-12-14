"""Pin complete original lookup helpers and the one unreachable duplicate LI."""
from pathlib import Path
import csv,hashlib,json,re,struct
from tools.experiments.game_queued_event_router_1502a8a0_match import *
def main():
    dest=O/'interface-v11.json';assert not dest.exists()
    rom=(R/'conker/conker.us.bin').read_bytes();pins=json.loads((B/'fingerprints.json').read_bytes());assert hashlib.sha256(rom).hexdigest()==pins['inputs']['conker/conker.us.bin']
    helpers={};supplemental={}
    for name,asm,source in(('func_15083E90','conker/asm/AEB40.s','conker/src/game/generated_AEB40.c'),('func_151149AC','conker/asm/13D350.s','conker/src/game/generated_13D350.c')):
        path=B/asm
        if not path.exists():path=R/asm;supplemental[asm]=sha(path)
        else:assert sha(path)==sha(R/asm)
        text=path.read_text();m=re.search('glabel '+name+r'\n[\s\S]*?endlabel '+name,text);assert m
        rows=re.findall(r'/\* ([0-9A-F]+) ([0-9A-F]+) ([0-9A-F]{8}) \*/',m[0]);assert rows
        start=int(rows[0][0],16);entry=int(rows[0][1],16);data=b''.join(struct.pack('>I',int(w,16))for _,_,w in rows);assert data==rom[start:start+len(data)]
        assert all(int(at,16)==start+4*i and int(va,16)==entry+4*i for i,(at,va,_)in enumerate(rows))
        (O/('original-helper-'+name+'.bin')).write_bytes(data);(O/('original-helper-'+name+'.s')).write_text('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+m[0]+'\n')
        assert sha(R/source)==pins['inputs'][source]
        helpers[name]=dict(VA=hex(entry),ROM=hex(start),words=len(rows),SHA256=hashlib.sha256(data).hexdigest(),source=source,source_SHA256=sha(R/source),original_ASM=asm,original_ASM_SHA256=sha(path),actual_source_API='u8 *(u8)',full_original_body_pinned=True)
    words=struct.unpack('>147I',(O/'original-target.bin').read_bytes());assert words[31]==0x1000000C and words[32]==0x24430014 and words[33]==0x24010003
    targets=[];returns=[];falls=[]
    for i,w in enumerate(words):
        op=w>>26
        if op in(1,4,5,6,7,20,21,22,23):
            targets.append(i+1+(((w&65535)^32768)-32768))
            unconditional=op==4 and w>>21&31==0 and w>>16&31==0
            if not unconditional:falls.append(i+2)
        if op==3:returns.append(i+2)
    assert 33 not in targets+returns+falls
    # Sequential entry to word33 is blocked by word31's unconditional branch
    # and word32 is its delay slot. There is no in-body branch or JAL return.
    report=dict(passed=True,helpers=helpers,supplemental_original_ASM_inputs=supplemental,root147_words_all_retained=True,normally_reachable_words=146,unreachable_word=33,unreachable_opcode='0x24010003',unconditional_branch_word=31,branch_target_word=44,delay_slot_word=32,no_interior_branch_or_call_return_to_word33=True,no_forced_interior_entry_execution_claimed=True,remaining_three_event_handlers_are_unimplemented_placeholders=True,full_gameplay_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
