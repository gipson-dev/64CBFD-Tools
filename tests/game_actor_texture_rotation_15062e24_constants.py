"""Pin the connected original helper's input constant to the frozen accepted ELF."""
from pathlib import Path
from tools.experiments import game_actor_texture_rotation_15062e24_packet as target_packet
import hashlib,json,struct
O=target_packet.OUT
def verify():
    target_packet.prepare()
    path=O/'baseline/conker/build/conker.us.elf';data=path.read_bytes()
    h=struct.unpack_from('>16sHHIIIIIHHHHHH',data);assert h[0][:6]==b'\x7fELF\x01\x02'
    sections=[struct.unpack_from('>10I',data,h[6]+i*h[11]) for i in range(h[12])]
    hits=[s for s in sections if s[1]==1 and s[3]<=0x8009dea0 and 0x8009dea4<=s[3]+s[5]]
    assert len(hits)==1;s=hits[0];at=s[4]+0x8009dea0-s[3]
    value=struct.unpack_from('>I',data,at)[0];assert value==0x3c8efa35
    q=dict(address=hex(0x8009dea0),bits=hex(value),frozen_ELF_sha256=hashlib.sha256(data).hexdigest(),
        source='accepted N102 ELF .game_data',matching_credit=0)
    (O/'constants.json').write_bytes((json.dumps(q,indent=2)+'\n').encode())
    return value
if __name__=='__main__':print(json.dumps(verify()))
