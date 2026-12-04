// Owner-local diagnostic host: preserve WiiKit's explicit no-video/no-audio
// mode without requiring SDL. No guest CPU or SDK functions are replaced.
#include "rt.h"
#include "video.h"
VideoPerf g_vperf;
bool g_vperf_on = false;
bool video_enabled() { return false; }
void video_configure(const VideoOptions& o) { if (o.enabled || o.dump_dir) rt_die("UC_HEADLESS_VIDEO_UNAVAILABLE"); }
bool video_submit(std::vector<uint8_t>&, int, int) { rt_die("UC_HEADLESS_UNEXPECTED_VIDEO_SUBMIT"); }
void video_set_xfb(uint32_t) {}
void video_retrace() {}
void video_set_lines(uint32_t) {}
bool video_efb_read(std::vector<uint32_t>&, std::vector<uint32_t>&) { return false; }
bool video_copy_read(uint32_t, int, int, std::vector<uint8_t>&) { return false; }
PadState video_pad() { return {}; }
ClassicState video_classic(int) { return {}; }
void video_set_rumble(int, bool) {}
void video_set_relative_mouse(bool) {}
void video_take_mouse_motion(float& dx, float& dy) { dx = dy = 0; }
void write_png(const std::string&, int, int, const uint8_t*) { rt_die("UC_HEADLESS_PNG_UNAVAILABLE"); }
void video_run(const char*) { rt_die("UC_HEADLESS_VIDEO_UNAVAILABLE"); }
void audio_init(bool enabled) { if (enabled) rt_die("UC_HEADLESS_AUDIO_UNAVAILABLE"); }
void audio_play(const uint8_t*, uint32_t, uint32_t) {} // explicitly disabled audio output
