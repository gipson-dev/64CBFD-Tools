"""Vary native record addresses without changing production source or compiler flags."""
def varied_records(s):
    before='static struct {u8 prefix[32];RecordStorage record;} storage;'
    after='''typedef struct {u8 prefix[32];RecordStorage record;} FixtureStorage;
static FixtureStorage storageInstances[2];
static FixtureStorage *storageAddress;
static volatile u32 fixtureIndex;
#define storage (*storageAddress)'''
    assert s.count(before)==1
    s=s.replace(before,after)
    before='c=&cases[n];active=c;error=callCount=0;'
    after='c=&cases[n];fixtureIndex=n&1;storageAddress=&storageInstances[fixtureIndex];active=c;error=callCount=0;'
    assert s.count(before)==1
    return s.replace(before,after)
