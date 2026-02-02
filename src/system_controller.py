import math
import numpy as np
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import screen_brightness_control as sbc

class VolumeController:
    def __init__(self):
        devices = AudioUtilities.GetSpeakers()
        interface = devices.EndpointVolume
        self.volume = interface
        self.vol_range = self.volume.GetVolumeRange()
        self.min_vol = self.vol_range[0]
        self.max_vol = self.vol_range[1]

    def set_volume(self, level_percentage):
        # Convert percentage (0-100) to dB range
        # Simple linear interpolation for now, though volume is logarithmic
        # Typically min_vol is around -65.25 and max is 0.0
        
        # We can map straight from percentage to the dB range
        target_vol = np.interp(level_percentage, [0, 100], [self.min_vol, self.max_vol])
        self.volume.SetMasterVolumeLevel(target_vol, None)
    
    def get_volume(self):
        current_db = self.volume.GetMasterVolumeLevel()
        return np.interp(current_db, [self.min_vol, self.max_vol], [0, 100])

class BrightnessController:
    def __init__(self):
        pass # No specific init needed for sbc usually

    def set_brightness(self, level_percentage):
        try:
            sbc.set_brightness(int(level_percentage))
        except Exception as e:
            print(f"Error setting brightness: {e}")

    def get_brightness(self):
        return sbc.get_brightness()[0]
