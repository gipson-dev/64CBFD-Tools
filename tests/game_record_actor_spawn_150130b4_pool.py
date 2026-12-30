from tools.experiments import game_record_actor_spawn_150130b4_packet as target_packet
"""Replay each compact candidate with its own relocated compiler jump table."""
from pathlib import Path
import hashlib,importlib.util,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests import game_record_actor_spawn_150130b4_reference as g

from tools.tests.game_owner_pool import normalized_pools
POOL=0x71000
def load(label):
 return load_object(O/(label+'-owner.o'))

def load_object(obj):
 raw,refs=g.payload(obj,'func_150130B4');special={'memcpy':g.COPY,'.rodata':POOL};symbols={n:special[n]if n in special else int(n.removesuffix('_game').rsplit('_',1)[1],16)for rows in refs.values()for _,n in rows};w=g.bound_blob(raw,refs,symbols)
 pool,entries=normalized_pools(obj)['.rodata'];b=bytearray(pool)
 for off,fn,addend in entries:assert fn=='func_150130B4';struct.pack_into('>I',b,off,g.ENTRY+addend)
 assert len(entries)==19 and len(b)==80
 return w,{POOL+i:v for i,v in enumerate(b)}
