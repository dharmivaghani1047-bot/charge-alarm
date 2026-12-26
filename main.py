from kivy.app import App
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.slider import Slider
from kivy.utils import platform

if platform == "android":
    from jnius import autoclass

    PythonActivity = autoclass("org.kivy.android.PythonActivity")
    Intent = autoclass("android.content.Intent")
    IntentFilter = autoclass("android.content.IntentFilter")
    BatteryManager = autoclass("android.os.BatteryManager")
    RingtoneManager = autoclass("android.media.RingtoneManager")
    AudioAttributes = autoclass("android.media.AudioAttributes$Builder")


class BatteryAlarmLayout(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=24, spacing=16, **kwargs)
        self.target_pct = 100
        self.alarm_triggered = False
        self.ringtone = None

        self.status_label = Label(text="Battery: --% | Plugged: --", font_size="22sp")
        self.target_label = Label(text="Target: 100%", font_size="18sp")

        self.slider = Slider(min=50, max=100, value=100, step=1)
        self.slider.bind(value=self.on_target_change)

        self.stop_btn = Button(text="Stop Alarm", size_hint_y=None, height=120, disabled=True)
        self.stop_btn.bind(on_press=self.stop_alarm)

        self.add_widget(self.status_label)
        self.add_widget(self.target_label)
        self.add_widget(self.slider)
        self.add_widget(self.stop_btn)

        Clock.schedule_interval(self.check_battery, 5)

    def on_target_change(self, instance, value):
        self.target_pct = int(value)
        self.target_label.text = f"Target: {self.target_pct}%"

    def read_android_battery(self):
        context = PythonActivity.mActivity
        battery_intent = context.registerReceiver(None, IntentFilter(Intent.ACTION_BATTERY_CHANGED))
        if battery_intent is None:
            return None, False, False

        level = battery_intent.getIntExtra(BatteryManager.EXTRA_LEVEL, -1)
        scale = battery_intent.getIntExtra(BatteryManager.EXTRA_SCALE, -1)
        status = battery_intent.getIntExtra(BatteryManager.EXTRA_STATUS, -1)
        plugged = battery_intent.getIntExtra(BatteryManager.EXTRA_PLUGGED, 0)

        if level < 0 or scale <= 0:
            return None, False, False

        pct = int((level * 100) / scale)
        is_plugged = plugged != 0
        is_full = status == BatteryManager.BATTERY_STATUS_FULL or pct >= self.target_pct
        return pct, is_plugged, is_full

    def check_battery(self, dt):
        if platform != "android":
            self.status_label.text = "Desktop preview: Android JNI required"
            return

        pct, is_plugged, is_full = self.read_android_battery()
        if pct is None:
            return

        self.status_label.text = f"Battery: {pct}% | Plugged: {'Yes' if is_plugged else 'No'}"

        if is_plugged and is_full and not self.alarm_triggered:
            self.alarm_triggered = True
            self.play_alarm()
        elif not is_plugged:
            self.alarm_triggered = False
            self.stop_alarm()

    def play_alarm(self):
        context = PythonActivity.mActivity
        uri = RingtoneManager.getDefaultUri(RingtoneManager.TYPE_ALARM)
        self.ringtone = RingtoneManager.getRingtone(context, uri)
        attrs = (
            AudioAttributes()
            .setUsage(AudioAttributes().USAGE_ALARM if hasattr(AudioAttributes, "USAGE_ALARM") else 4)
            .build()
        )
        try:
            self.ringtone.setAudioAttributes(attrs)
        except Exception:
            pass
        self.ringtone.play()
        self.stop_btn.disabled = False

    def stop_alarm(self, instance=None):
        if self.ringtone is not None and self.ringtone.isPlaying():
            self.ringtone.stop()
        self.stop_btn.disabled = True


class BatteryAlarmApp(App):
    def build(self):
        return BatteryAlarmLayout()


if __name__ == "__main__":
    BatteryAlarmApp().run()
