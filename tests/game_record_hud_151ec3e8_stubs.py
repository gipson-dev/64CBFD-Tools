"""Typed unrecovered service homes: full padded identities and stale controls."""
from pathlib import Path
import csv,io,json,struct,sys
from tools.experiments import game_record_hud_151ec3e8_match as p
from tools.tests.game_record_hud_151ec3e8_objects import STUBS,OWNER,MASTER,pc,pg
def main():
    selected=p.O/'selected-owner.o';rows=json.loads((p.O/'new-guard-rows.json').read_bytes());old=(p.B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(old.decode())));controls=[]
    for name in STUBS:
        for at,row in enumerate(rows):
            if row['function']!=name:continue
            bad=[dict(r)for r in rows];bad[at]['expected']='0xFFFFFFFF';out=io.StringIO(newline='');csv.DictWriter(out,fields,lineterminator='\n').writerows(bad);guard=p.O/('stale-home-'+name+'-'+row['offset']+'.csv');assert not guard.exists();guard.write_bytes(old+out.getvalue().encode())
            for kind in('generic','generated'):
                try:
                    if kind=='generic':pc.emit_padded_assembly(selected,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guard)
                    else:pg.emit_padded_assembly(selected,MASTER,filename=OWNER,word_patches_path=guard)
                except ValueError as ex:assert 'stale'in str(ex);controls.append([name,row['offset'],kind])
                else:raise AssertionError(('Stale typed-home guard accepted',name,row['offset'],kind))
        for kind in('generic','generated'):assert p.payload(p.O/('selected-'+kind+'.o'),name)==p.payload(p.O/('before-'+kind+'.o'),name)
    text=(p.O/'selected-source.c').read_text();assert 'Gfx *func_151EE184(Gfx *commands)'in text and 'Gfx *func_151EEBE8(Gfx *commands, s32 icon)'in text
    asm=(p.B/'conker/asm/215960.s').read_text();a=asm.index('glabel func_151EEBE8\n');b=asm.index('endlabel func_151EEBE8',a);body=asm[a:b];assert 'sw         $a1, 0x9C($sp)'in body and 'lw         $v1, 0x9C($sp)'in body
    result=dict(services=list(STUBS),argument_words=[1,2],second_icon_argument_retained_full_word=True,three_unused_home_stores_omitted=True,six_effective_stale_home_controls=controls,both_padded_service_bodies_and_extents_identical_to_baseline=True,actual_service_semantics_unrecovered=True,service_matching_credit=0,source_installed=False,matching_credit=0);(p.O/'typed-service-qualification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
