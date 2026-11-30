from tools.experiments import game_triple_transform_emitter_15166b50_packet as target_packet
"""Both padders must reject stale, duplicated and relocation-corrupt guards."""
import csv,io,json
from tools.experiments import game_triple_transform_emitter_15166b50_owner as a
O=a.O;B=a.B
def main():
    target_packet.prepare()
    text=(O/'replay-proposed-guards.csv').read_text();rows=list(csv.DictReader(io.StringIO(text)));fields=list(rows[0]);ids=[i for i,r in enumerate(rows)if r['function']==a.FN];assert len(ids)==15
    failures=[]
    for kind in('generic','generated'):
        for label in('stale-expected','duplicate','wrong-relocation','unbound-offset'):
            changed=[dict(r)for r in rows];r=changed[ids[0]]
            if label=='stale-expected':r['expected']='0x80640286'
            elif label=='duplicate':changed.append(dict(r))
            elif label=='wrong-relocation':r['expected_relocations']='R_MIPS_LO16:D_800BE9C0'
            else:r['offset']='0x218'
            stream=io.StringIO();w=csv.DictWriter(stream,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(changed);path=O/('control-'+kind+'-'+label+'.csv');path.write_text(stream.getvalue())
            try:a.emit(O/'qualified-owner.o',kind,path);raise RuntimeError('failed to reject '+label)
            except (ValueError,AssertionError)as e:assert str(e)
            failures.append(kind+':'+label)
    receipt=dict(fail_closed_controls=failures,unchanged_proposed_guards=True,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-guard-controls.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True);return receipt
if __name__=='__main__':main()
