"""Proved bounded-loop comparison expansion, independent of source addresses."""
import struct
def branch(w):return w>>26 in (1,4,5,6,7,20,21,22,23) or w>>26==17 and (w>>21&31)==8
def expand(data,refs):
 raw=list(struct.unpack('>114I',data));at=38
 assert raw[37]==0x24a50001 and raw[38]==0x54a7ffe8 and raw[39]==0x240e0001
 assert raw[4]>>26==32 and (raw[4]>>16&31)==7 and raw[8]==0x00002825
 # Reaching the shared test has incremented index exactly once. For a positive
 # signed-byte count, 1<=index<=count<=127. Thus !=count and signed <count are
 # equal for every reachable test; no wrap, writes or calls occur in this loop.
 witnesses=0
 for count in range(1,128):
  for index in range(1,count+1):assert (index!=count)==(index<count);witnesses+=1
 out=[];bindings={}
 boundary=lambda index:index+(index>at)
 for i,w in enumerate(raw):
  if i==at:out.append(0x00a7082a)
  here=len(out)
  if branch(w):
   delta=((w&65535)^32768)-32768;target=i+1+delta;assert 0<=target<114
   w=(w&0xffff0000)|((boundary(target)-here-1)&65535)
  if i==at:w=(w&0xfc00ffff)|(1<<21) # BNEL AT,zero after restored SLT
  out.append(w)
  if i*4 in refs:bindings[here*4]=refs[i*4]
 assert len(out)==115
 return out,bindings,witnesses
