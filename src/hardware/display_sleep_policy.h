#pragma once
#include <cstdint>

// UI-task owned; no panel commands, allocations or persistent writes.
class DisplaySleepPolicy {
    uint32_t last_activity_ = 0;
    bool started_ = false, asleep_ = false, swallow_ = false;
public:
    bool update(uint32_t now, bool idle_allowed, bool pressed, bool weight_activity, uint32_t timeout) {
        if (!started_) { started_ = true; last_activity_ = now; }
        if (!idle_allowed || pressed || weight_activity || !timeout) {
            if (asleep_ && pressed) swallow_ = true;
            last_activity_ = now; asleep_ = false;
        } else if (uint32_t(now - last_activity_) >= timeout) asleep_ = true;
        return asleep_;
    }
    bool allow_touch(bool pressed) {
        if (asleep_) return false;
        if (swallow_) { if (!pressed) swallow_ = false; return false; }
        return true;
    }
};
