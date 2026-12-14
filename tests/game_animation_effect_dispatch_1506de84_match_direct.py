from tools.experiments.game_animation_effect_dispatch_1506de84_match import *
def put(name,data):
    with (O/name).open('xb') as f:f.write(data)
import re
src=O/'try-v4-local.c'
def main():
    paths=execute(src,'direct-v5',True)
    raw,padded=paths['owner'],paths['padded']
    result=[compare(paths[k],'direct-v5',O/(BASE+'-'+k+'.o'),k)for k in ('owner','padded')]
    assert all(r['frame']==40 and r['words']==r['direct']==154 and r['unchanged_neighbors']==327 for r in result)
    tab=json.loads((O/'recovery-v2.json').read_bytes())['destination_offsets']
    expect=(bytes(64),tuple((i*4,FN,v) for i,v in enumerate(tab)))
    assert normalized_pools(raw)['.rodata']==expect and normalized_pools(O/(BASE+'-owner.o'))['.rodata']==None
    assert normalized_pools(padded)==normalized_pools(O/(BASE+'-padded.o'))
    aa,ar=payload(raw,FN);bb,br=payload(padded,FN)
    assert aa==bb and {k:[(t,('jtbl_80099D54_game' if n=='.rodata'else n))for t,n in v] for k,v in ar.items()}==br
    assert set(k for k,v in ar.items()if v[0][1]=='.rodata')=={28,36}
    assert not any(FN in x for x in (B/'conker/retail_word_patches.us.csv').read_text().splitlines())
    def warnings(label):
        return [re.sub(r'Warning (\d+): .*?, line \d+:',r'Warning \1:',s) for s in (O/(label+'-stage1.log')).read_text().splitlines() if 'Warning' in s]
    assert warnings(BASE)==warnings('direct-v5')
    row=dict(passed=True,source_SHA256=sha(src),Makefile_SHA256=sha(O/'Makefile-v2'),raw_SHA256=sha(raw),padded_SHA256=sha(padded),words=154,direct=154,guards=0,new_asm=0,frame=40,identical_warning_messages=len(warnings(BASE)),unchanged_other_functions=327,table_entries=14,table_exact=True,table_relocations=[28,36],source_installed=False,new_matching_credit=0)
    put('direct-qualification-v5.json',(json.dumps(row,indent=2)+'\n').encode());print(json.dumps(row))
if __name__=='__main__':main()
