#pragma once
#include <cstdint>
#include <Preferences.h>

namespace WeightWakeSettings {
inline uint32_t valid(uint32_t grams) { return grams >= 1 && grams <= 5 ? grams : 1; }
inline uint32_t& cached() {
    static uint32_t grams = [] {
        Preferences prefs;
        if (!prefs.begin("brightness", true)) return uint32_t(1);
        const auto saved = prefs.getUInt("wake_g", 1);
        prefs.end();
        return valid(saved);
    }();
    return grams;
}
inline uint32_t get() { return cached(); }
inline bool save(uint32_t grams) {
    if (grams < 1 || grams > 5) return false;
    if (grams == get()) return true;
    Preferences prefs;
    if (!prefs.begin("brightness", false)) return false;
    const bool saved = prefs.putUInt("wake_g", grams) == sizeof(uint32_t);
    prefs.end();
    if (saved) cached() = grams;
    return saved;
}
}
