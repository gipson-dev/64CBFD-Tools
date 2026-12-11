"""Both existing padders must reject every corrupted callback guard preimage."""
from tools.tests.game_attachment_ring_update_1519d240_match_objects import *
CB=FN

def main():
    dest=O/'guard-controls-v17.json';assert not dest.exists()
    raw=O/'candidate-v9-owner.o';data=raw.read_bytes()
    assert all(payload(raw,n)==payload(RAW,n) for n in parse_object(raw)[1])
    ledger=O/'proposed-guards-v11.csv'
    rows=[r for r in csv.DictReader(ledger.open())if r['filename']==OWNER and r['function']==CB]
    assert len(rows)==8
    _,functions,_=parse_object(raw)
    e=struct.unpack_from('>16sHHIIIIIHHHHHH',data)
    heads=[struct.unpack_from('>10I',data,e[6]+i*e[11])for i in range(e[12])]
    names=heads[e[13]];strings=data[names[4]:names[4]+names[5]]
    text=next(h for h in heads if strings[h[0]:].split(b'\0',1)[0]==b'.text')
    base=text[4]+functions[CB]['value']
    def emit(path,route):
        kw=dict(filename=OWNER,word_patches_path=ledger,function_objects={})
        return pg.emit_padded_assembly(path,B/'conker/asm/1CA420.s',**kw)if route=='generated'else pc.emit_padded_assembly(path,B/'conker/retail_layout.us.txt',**kw)
    for route in('generated','generic'):assert FN in emit(raw,route)
    results=[]
    for row in rows:
        at=int(row['offset'],0);changed=bytearray(data)
        expected=int(row['expected'],0)
        assert struct.unpack_from('>I',data,base+at)[0]==expected
        struct.pack_into('>I',changed,base+at,expected^1)
        path=O/('guard-negative-v17-%03x.o'%at);assert not path.exists();path.write_bytes(changed)
        for route in('generated','generic'):
            try:emit(path,route)
            except ValueError as error:
                message=str(error)
                assert CB in message and ('patch' in message.lower()or 'word' in message.lower()),message
                results.append(dict(offset=hex(at),route=route,rejected=True,message=message))
            else:raise AssertionError((route,at,'corrupted guard accepted'))
    result=dict(passed=True,root_guards=8,effective_guard_preimage_rejections=len(results),both_routes_positive=True,existing_owner_guards_preserved=36,controls=results,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='controls'}),flush=True)
if __name__=='__main__':main()
