"""Effective whole-body and binding controls for the loop-cut certificate."""
from tools.tests import game_record_mode_registry_1511f990_proof as p
import json
def main():
    original,raw=p.programs();positive=p.certify((original,raw));controls=[]
    edits=[('lookup-index',20,0x258c0001,0x258c0002),('capacity',24,0x29810004,0x29810003),('scene-field',43,0x932e011b,0x932e011a),('caller-home',0,0xafa50004,0xafa50008),('height-width',57,0x0005c580,0x0005c540),('peer-shared-mask',129,0x332e0004,0x332e0008),('peer-pointer-reload',145,0x8d220000,0x01601025),('count-reload',150,0x8d08bfc0,0x00000000),('preserve-shared-bit',156,0x31d800fc,0x31d800f8),('final-mode',158,0x0303c825,0x0302c825)]
    for label,index,expected,changed in edits:
        words=list(raw[0]);assert words[index]==expected,(label,index,hex(words[index]),hex(expected));words[index]=changed
        try:p.certify((original,(tuple(words),raw[1])))
        except(AssertionError,p.Rejected)as ex:controls.append(dict(name=label,rejected_by=str(ex)[:600]))
        else:raise AssertionError(('Ineffective proof control',label))
    refs={k:list(v)for k,v in raw[1].items()};refs[16]=[('R_MIPS_LO16','D_800DBFC8')]
    try:p.certify((original,(raw[0],refs)))
    except(AssertionError,p.Rejected)as ex:controls.append(dict(name='binding',rejected_by=str(ex)[:600]))
    else:raise AssertionError('Binding control ineffective')
    row=dict(function=p.FN,effective_controls=controls,whole_body_positive_partitions=positive['total_partitions'],source_installed=False,matching_credit=0)
    (p.O/'proof-controls-v63.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
