"""Compile actual sleep/touch code: wake gesture, busy guards and pixel-shift mapping."""
from pathlib import Path
import subprocess,tempfile,os
ROOT=Path(__file__).resolve().parents[1]
s=(ROOT/'src/hardware/display_manager.cpp').read_text();sleep=s[s.index('void DisplayManager::update_sleep()'):s.index('// Update the refresh area')];touch=s[s.index('void DisplayManager::touchpad_read_cb('):s.index('uint32_t DisplayManager::millis_cb()')]
code=r'''
#include "display_sleep_policy.h"
#include "pixel_shift.h"
#include <cassert>
#include <vector>
#include <cstdio>
uint32_t now=0;uint32_t millis(){return now;}int invalidations=0;
void* lv_screen_active(){return nullptr;}void lv_obj_invalidate(void*){++invalidations;}
constexpr int CO5300_C_DISPOFF=0x28,CO5300_C_DISPON=0x29,LV_INDEV_STATE_RELEASED=0,LV_INDEV_STATE_PRESSED=1;
struct lv_indev_t{};struct lv_indev_data_t{int state;oled::Point point;};
struct TouchData{int x=100,y=100;bool pressed=false;};struct Touch{TouchData data;bool is_pressed(){return data.pressed;}TouchData get_touch_data(){return data;}};
struct Bus{std::vector<int> commands;void sendCommand(int c){commands.push_back(c);}};
struct DisplayManager{DisplaySleepPolicy sleep_policy_;bool sleeping_=false,idle_allowed_=true,weight_activity_=false;uint32_t sleep_timeout_ms_=1000;int screen_width=280,screen_height=456;Touch touch_driver;Bus* bus;oled::PixelShift pixel_shift_;void update_sleep();static void touchpad_read_cb(lv_indev_t*,lv_indev_data_t*);};DisplayManager* g_display_manager;
'''+sleep+touch+r'''
int main(){Bus b;DisplayManager d;d.bus=&b;g_display_manager=&d;lv_indev_data_t event{};
 d.update_sleep();now=999;d.update_sleep();assert(!d.sleeping_);now=1000;d.update_sleep();assert(d.sleeping_&&b.commands.back()==CO5300_C_DISPOFF);
 d.weight_activity_=true;now=2000;d.update_sleep();assert(!d.sleeping_&&b.commands.back()==CO5300_C_DISPON&&invalidations==1);
 d.touch_driver.data.pressed=true;DisplayManager::touchpad_read_cb(nullptr,&event);assert(event.state==LV_INDEV_STATE_PRESSED); // weight wake does not swallow a fresh tap
 d.touch_driver.data.pressed=false;d.weight_activity_=false;now=3000;d.update_sleep();assert(d.sleeping_);
 d.touch_driver.data.pressed=true;now=3001;d.update_sleep();assert(!d.sleeping_&&b.commands.back()==CO5300_C_DISPON&&invalidations==2);
 for(int i=0;i<5;++i){DisplayManager::touchpad_read_cb(nullptr,&event);assert(event.state==LV_INDEV_STATE_RELEASED);}d.touch_driver.data.pressed=false;DisplayManager::touchpad_read_cb(nullptr,&event);assert(event.state==LV_INDEV_STATE_RELEASED);
 d.touch_driver.data.pressed=true;DisplayManager::touchpad_read_cb(nullptr,&event);assert(event.state==LV_INDEV_STATE_PRESSED&&event.point.x==100);
 d.touch_driver.data.pressed=false;d.weight_activity_=false;now=4002;d.update_sleep();assert(d.sleeping_);
 d.idle_allowed_=false;d.update_sleep();assert(!d.sleeping_); // physical motor/OTA/UI guards wake on the next display poll
 d.idle_allowed_=true;now=6000;d.update_sleep();assert(d.sleeping_);d.sleep_timeout_ms_=0;d.update_sleep();assert(!d.sleeping_);
 d.pixel_shift_.reset(0);d.pixel_shift_.update(60000,true);d.touch_driver.data.pressed=true;DisplayManager::touchpad_read_cb(nullptr,&event);assert(event.point.x==98);
 DisplaySleepPolicy wrap;assert(!wrap.update(UINT32_MAX-499,true,false,false,1000));assert(!wrap.update(499,true,false,false,1000));assert(wrap.update(500,true,false,false,1000));
 puts("PASS: actual panel commands,qualified-weight-wake,wake press/hold/release suppression,busy/Off wake,pixel-shift touch coordinates and rollover");}
'''
with tempfile.TemporaryDirectory() as name:
 d=Path(name);(d/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++17','-fsanitize='+os.environ.get('TEST_SANITIZERS','address,undefined'),'-I'+str(ROOT/'src/hardware'),str(d/'test.cpp'),'-o',str(d/'test')],check=True);subprocess.run([str(d/'test')],check=True)
