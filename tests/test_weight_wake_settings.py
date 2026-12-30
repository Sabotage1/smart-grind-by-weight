from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as name:
 d=Path(name)
 (d/'Preferences.h').write_text('''#pragma once
#include <cstdint>
#include <cstring>
struct Preferences {
 inline static uint32_t stored=INITIAL;
 inline static bool begin_ok=true,write_ok=true;
 inline static unsigned writes=0;
 bool begin(const char* ns,bool){return begin_ok && !strcmp(ns,"brightness");}
 uint32_t getUInt(const char* key,uint32_t){return !strcmp(key,"wake_g")?stored:999;}
 unsigned putUInt(const char* key,uint32_t value){if(!write_ok||strcmp(key,"wake_g"))return 0;stored=value;++writes;return sizeof(uint32_t);}
 void end(){}
};
''')
 (d/'test.cpp').write_text('''#include "system/weight_wake_settings.h"
#include <cassert>
int main(){using namespace WeightWakeSettings;assert(get()==valid(INITIAL));
 for(uint32_t g=1;g<=5;++g){assert(save(g));assert(get()==g);assert(valid(Preferences::stored)==g);}
 assert(!save(0)&&!save(6));assert(get()==5);
 auto writes=Preferences::writes;assert(save(5));assert(Preferences::writes==writes);
 Preferences::write_ok=false;assert(!save(2)&&get()==5);Preferences::write_ok=true;
 Preferences::begin_ok=false;assert(!save(2)&&get()==5);
}
''')
 for initial in [0,1,2,3,4,5,6,0xffffffff]:
  subprocess.run(['c++','-std=c++17','-fsanitize=undefined',f'-DINITIAL={initial}u','-I'+str(d),'-I'+str(ROOT/'src'),str(d/'test.cpp'),'-o',str(d/'test')],check=True)
  subprocess.run([str(d/'test')],check=True)
print('PASS: persisted 1–5 g, invalid stored values, restart load, unchanged writes, storage failure rollback')
