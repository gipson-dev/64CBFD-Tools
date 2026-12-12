from tools.experiments.game_script_query_1509e3dc_match import *
from tools.tests import game_script_query_1509e3dc_match_normalization as norm
def main():
    norm.main();raw=O/'candidate-v13-owner.o';before=raw.read_bytes();h=norm.ELF_HEADER.unpack_from(before);hs=[norm.SECTION_HEADER.unpack_from(before,h[6]+i*h[11])for i in range(h[12])];ns=hs[h[13]];strings=before[ns[4]:ns[4]+ns[5]];named={norm.read_c_string(strings,r[0]):r for r in hs};_,fns,_=parse_object(raw);start=fns[FN]['value']
    text=named['.text'];table=named['.rodata'];rel=named['.rel.rodata'];rt=named['.rel.text'];sy=hs[rt[6]];sn=hs[sy[6]];ss=before[sn[4]:sn[4]+sn[5]]
    symbols={norm.read_c_string(ss,r[0]):i for i,at in enumerate(range(sy[4],sy[4]+sy[5],16))if(r:=norm.SYMBOL.unpack_from(before,at))[0]};mutants=[]
    bad=bytearray(before);bad[text[4]+start+3]^=1;mutants.append(('frame',bad))
    bad=bytearray(before);struct.pack_into('>I',bad,text[4]+start+12*4,0x00402025);mutants.append(('old-V0-consumed-before-definition',bad))
    bad=bytearray(before);bad[table[4]:table[4]+4]=bad[table[4]+4:table[4]+8];mutants.append(('wrong-switch-target',bad))
    bad=bytearray(before);off,info=norm.RELOCATION.unpack_from(bad,rel[4]);struct.pack_into('>I',bad,rel[4]+4,(info&~255)|4);mutants.append(('wrong-table-relocation-kind',bad))
    bad=bytearray(before)
    for at in range(rt[4],rt[4]+rt[5],8):
        off,info=norm.RELOCATION.unpack_from(bad,at)
        if off==start+13*4:struct.pack_into('>I',bad,at+4,(symbols['func_1508B194']<<8)|(info&255));break
    else:raise AssertionError('Missing first helper binding')
    mutants.append(('wrong-helper-binding',bad));rejected=[]
    for name,data in mutants:
        p=O/('bad-static-'+name+'.o');assert not p.exists();p.write_bytes(data)
        try:norm.derive(p)
        except (AssertionError,KeyError):rejected.append(name)
        else:raise AssertionError(('Static control accepted',name))
    assert len(rejected)==5
    for n in ('guard-additions-v16.csv','guards-without-placeholder-v16.csv','selected-guards-v16.csv','retired-placeholder-guards-v16.json'):assert sha(O/n)==MANIFEST['originals'][n]
    row=dict(passed=True,effective_static_controls=rejected,all22_table_entries_proved=True,default_zero_and_four_allocation_fields_proved=True,three_placeholder_only_guards_retired=True,source_installed=False,matching_credit=0);(O/'static-controls.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
