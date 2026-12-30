#pragma once
#include <Arduino_GFX_Library.h>
#include <lvgl.h>
#include "touch_driver.h"
#include "display_sleep_policy.h"
#include "pixel_shift.h"
#include "../config/constants.h"

class DisplayManager {
private:
    Arduino_DataBus* bus;
    Arduino_GFX* gfx_device;
    lv_display_t* lvgl_display;
    lv_indev_t* lvgl_input;
    lv_color_t* draw_buffer;
    uint16_t* dma_staging_buffer;
    TouchDriver touch_driver;
    uint16_t dma_staging_rows;
    
    uint32_t screen_width;
    uint32_t screen_height;
    uint32_t buffer_size;
    bool initialized;
    DisplaySleepPolicy sleep_policy_;
    bool sleeping_ = false, idle_allowed_ = false, weight_activity_ = false;
    uint32_t sleep_timeout_ms_ = 300000;
    void update_sleep();
    oled::PixelShift pixel_shift_;
    bool pixel_shift_allowed_ = false;

public:
    void init();
    void update();
    void set_brightness(float brightness);
    void set_sleep_timeout(uint32_t ms) { sleep_timeout_ms_ = ms; }
    void allow_sleep(bool allowed) { idle_allowed_ = allowed; }
    void set_weight_activity(bool active) { weight_activity_ = active; }
    bool is_sleeping() const { return sleeping_; }
    void allow_pixel_shift(bool allowed) { pixel_shift_allowed_ = allowed; }
    
    uint32_t get_width() const { return screen_width; }
    uint32_t get_height() const { return screen_height; }
    bool is_initialized() const { return initialized; }
    TouchDriver* get_touch_driver() { return &touch_driver; }
    
private:
    static void display_flush_cb(lv_display_t* disp, const lv_area_t* area, uint8_t* px_map);
    static void display_rounder_cb(lv_event_t* e);
    static void touchpad_read_cb(lv_indev_t* indev, lv_indev_data_t* data);
    static uint32_t millis_cb();
};

extern DisplayManager* g_display_manager;
