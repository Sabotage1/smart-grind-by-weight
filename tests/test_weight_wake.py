"""Exercise the actual controller weight qualifier and sleep policy with sensor doubles."""
from pathlib import Path
import subprocess,tempfile,re
ROOT=Path(__file__).resolve().parents[1]
s=(ROOT/'src/ui/controllers/screen_timeout_controller.cpp').read_text()
personal=(ROOT/'src/hardware/display_idle_policy.h').exists()
expression=(re.search(r'const bool weight_activity = (.*?);',s,re.S).group(1) if personal else re.search(r'display->set_weight_activity\((.*?)\);',s,re.S).group(1))
definition=re.search(r'#define USER_WEIGHT_ACTIVITY_THRESHOLD_G[^\n]*',(ROOT/'src/config/user.h').read_text()).group()
header='display_idle_policy.h' if personal else 'display_sleep_policy.h'
update='return policy.update(t,true,false,w,1000,2000)==DisplayIdlePolicy::State::ASLEEP;' if personal else 'return policy.update(t,true,false,w,2000);'
policy='DisplayIdlePolicy' if personal else 'DisplaySleepPolicy'
code=r'''
#include <cassert>
#include <cmath>
#include <cstdio>
namespace WeightWakeSettings {unsigned threshold=1;unsigned get(){return threshold;}}
'''+definition+'\n#include "'+header+'"\n'+r'''
struct Sensor {bool calibrated=true,fault=false;float range=0;bool is_calibrated(){return calibrated;}bool has_hardware_fault(){return fault;}bool weight_range_exceeds(unsigned window,float threshold){assert(window==1000);return std::fabs(range)>=threshold;}};
bool qualified(Sensor* sensor){return 
'''+expression+';}\nint main(){'+policy+' policy;auto tick=[&](unsigned t,bool w){'+update+'};'+r'''
Sensor s;assert(!qualified(nullptr));assert(!tick(0,false));assert(tick(2000,false));
for(float noise:{0.f,.0068f,.046f,.99f}){s.range=noise;assert(!qualified(&s));assert(tick(2100,false));}
s.range=91.1f;s.fault=true;assert(!qualified(&s));s.fault=false;s.calibrated=false;assert(!qualified(&s));s.calibrated=true;
assert(qualified(&s));assert(!tick(2200,qualified(&s)));assert(policy.allow_touch(true)); // no wake touch exists for a weight event
s.range=0;assert(!qualified(&s));assert(tick(4200,qualified(&s)));s.range=1;assert(qualified(&s));assert(!tick(4201,qualified(&s)));
for(unsigned g=1;g<=5;++g){WeightWakeSettings::threshold=g;s.range=g-.1f;assert(!qualified(&s));s.range=g;assert(qualified(&s));s.range=90;assert(qualified(&s));}
puts("PASS: actual calibrated/fault gating,null sensor,sub-gram noise,all 1–5g thresholds,cup movement wake,subsequent tap and repeat sleep");}
'''
code=code.replace('#include <cmath>','#include <cmath>\n#include <initializer_list>')
with tempfile.TemporaryDirectory() as name:
 d=Path(name);(d/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++17','-fsanitize=undefined','-I'+str(ROOT/'src/hardware'),str(d/'test.cpp'),'-o',str(d/'test')],check=True);subprocess.run([str(d/'test')],check=True)
