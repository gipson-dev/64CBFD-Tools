"""Complete original caller/ROM census; no unproved return-value ABI claim."""
from tools.experiments.game_record_mode_registry_1511f990_match import *
import csv
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
def main():
    layout={r['function']:r for r in csv.DictReader((B/'conker/retail_layout.us.txt').open())};rom=(R/'conker/conker.us.bin').read_bytes();image=(B/'conker/build/conker.us.elf').read_bytes();rows=[]
    for name in('func_151189AC','func_15118F24','func_1511B07C'):
        row=layout[name];master=B/('conker/asm/'+row['filename'].removeprefix('generated_').removeprefix('game_')+'.s');text=master.read_text();a=text.index('glabel '+name+'\n');b=text.index('endlabel '+name,a)+len('endlabel '+name);snippet=text[a:b]+'\n';hits=list(re.finditer(r'/\*\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]{8})\s+\*/',snippet));words=tuple(int(m[3],16)for m in hits);entry=int(hits[0][2],16);offset=int(hits[0][1],16);blob=struct.pack('>%dI'%len(words),*words);assert rom[offset:offset+len(blob)]==blob
        (O/('original-caller-'+name+'.s')).write_text(snippet);(O/('original-caller-'+name+'.bin')).write_bytes(blob);at=elf_slot_offset(image,entry,len(blob));calls=[]
        for i,w in enumerate(words):
            if w>>26==3 and(((entry+i*4+4)&0xf0000000)|((w&0x3ffffff)<<2))==ENTRY:calls.append(dict(site=hex(entry+i*4),following_words=[f'{x:08X}'for x in words[i+2:i+18]],return_register_liveness_qualified=False))
        assert len(calls)==1;rows.append(dict(function=name,entry=hex(entry),words=len(words),ROM=hex(offset),sha256=hashlib.sha256(blob).hexdigest(),current_ELF_slot_literal_original=image[at:at+len(blob)]==blob,calls=calls))
    row=dict(function=FN,original_complete_caller_windows=rows,actual_direct_sites=[c['site']for r in rows for c in r['calls']],argument_and_return_ABI_qualification_pending=True,source_installed=False,matching_credit=0)
    (O/'interfaces-progress-v19.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
