"""T0xB4 countertop oven (verified on P40 Pro 3rd gen, sn8 7100038P).

Derived from the vendor Lua protocol T_0000_B4_7100038P_2026030201.lua and
real-device calibration against the Meiju app:

- The firmware only accepts parameters as ONE atomic workModeControl program
  (mode + temperatures + duration). Piecewise writes are dropped or
  rejected (verified), so this mapping exposes local_only staging entities
  (mode select + dual-zone temperature numbers + duration) that are never
  sent on their own; the start_program button composes them into a single
  atomic start command, mirroring the app's start button.
- The four presets were calibrated by driving each one from the Meiju app
  and reading the cloud state: bake = double_tube_1 (0x5301), grill =
  double_tube_hot_wind_tube_fan_1 (0x5901), multi-layer roast =
  multiple_layer_roast (0x6A01), air fry = double_tube_hot_wind_tube_fan_6
  (0x5906). All four accept dual-zone tube temperatures.
- Stopping: the firmware rejected remote work_status transitions while
  running (execute=status_nonsupport) and remote power off
  (execute=function_nonsupport); stopping happens on the appliance panel.
  work_status/work_mode are therefore read-only sensors.
- Temperature ceiling 230 C verified via the app (bake at 230 echoed back).
"""

from homeassistant.const import Platform, UnitOfTemperature, UnitOfTime
from homeassistant.components.sensor import SensorStateClass, SensorDeviceClass
from homeassistant.components.binary_sensor import BinarySensorDeviceClass
from homeassistant.components.switch import SwitchDeviceClass

DEVICE_MAPPING = {
    "default": {
        "rationale": ["off", "on"],
        "queries": [{}],
        "centralized": [
            "work_status", "work_mode", "lock", "furnace_light", "door_open",
            "temperature_above", "temperature_underside", "pre_heat",
            "cur_temperature", "cur_temperature_underside",
            "work_hour", "work_minute", "work_second",
            "lack_water", "lack_box", "change_water", "error_code",
            "high_temperature", "flip_side", "dissipate_heat",
        ],
        "entities": {
            Platform.BINARY_SENSOR: {
                "door_open": {
                    "device_class": BinarySensorDeviceClass.DOOR,
                },
                "lack_water": {
                    "device_class": BinarySensorDeviceClass.PROBLEM,
                    "rationale": [0, 1],
                },
                "lack_box": {
                    "device_class": BinarySensorDeviceClass.PROBLEM,
                    "rationale": [0, 1],
                },
                "change_water": {
                    "device_class": BinarySensorDeviceClass.PROBLEM,
                    "rationale": [0, 1],
                },
                "error_code": {
                    "device_class": BinarySensorDeviceClass.PROBLEM,
                    "rationale": [0, 1],
                },
                "high_temperature": {
                    "device_class": BinarySensorDeviceClass.PROBLEM,
                    "rationale": [0, 1],
                },
                "flip_side": {
                    "device_class": BinarySensorDeviceClass.PROBLEM,
                    "rationale": [0, 1],
                },
                "dissipate_heat": {
                    "device_class": BinarySensorDeviceClass.RUNNING,
                    "rationale": ["off", "work"],
                },
            },
            Platform.SWITCH: {
                "lock": {
                    "device_class": SwitchDeviceClass.SWITCH,
                },
                "furnace_light": {
                    "device_class": SwitchDeviceClass.SWITCH,
                },
            },
            Platform.BUTTON: {
                "start_program": {
                    "command": {
                        "work_mode": "{staged:staged_work_mode}",
                        "temperature_above": "{staged:staged_temperature_above}",
                        "temperature_underside": "{staged:staged_temperature_underside}",
                        "work_hour": "{staged:staged_duration_minutes:hour}",
                        "work_minute": "{staged:staged_duration_minutes:minute}",
                        "work_second": 0,
                    },
                },
            },
            Platform.SELECT: {
                "staged_work_mode": {
                    "local_only": True,
                    "options": {
                        "double_tube_1": {"work_mode": "double_tube_1"},
                        "double_tube_hot_wind_tube_fan_1": {
                            "work_mode": "double_tube_hot_wind_tube_fan_1"
                        },
                        "multiple_layer_roast": {"work_mode": "multiple_layer_roast"},
                        "double_tube_hot_wind_tube_fan_6": {
                            "work_mode": "double_tube_hot_wind_tube_fan_6"
                        },
                    },
                },
            },
            Platform.NUMBER: {
                "staged_temperature_above": {
                    "local_only": True,
                    "restore": True,
                    "min": 30,
                    "max": 230,
                    "step": 5,
                },
                "staged_temperature_underside": {
                    "local_only": True,
                    "restore": True,
                    "min": 30,
                    "max": 230,
                    "step": 5,
                },
                "staged_duration_minutes": {
                    "local_only": True,
                    "restore": True,
                    "min": 1,
                    "max": 179,
                    "step": 1,
                },
            },
            Platform.SENSOR: {
                "work_status": {
                    "options": [
                        "standby", "work", "pause", "save_power",
                        "work_finish", "order", "wait_to_start",
                    ],
                },
                "work_mode": {
                    "icon": "mdi:stove",
                },
                "temperature_above": {
                    "device_class": SensorDeviceClass.TEMPERATURE,
                    "unit_of_measurement": UnitOfTemperature.CELSIUS,
                },
                "temperature_underside": {
                    "device_class": SensorDeviceClass.TEMPERATURE,
                    "unit_of_measurement": UnitOfTemperature.CELSIUS,
                },
                "cur_temperature": {
                    "device_class": SensorDeviceClass.TEMPERATURE,
                    "unit_of_measurement": UnitOfTemperature.CELSIUS,
                    "state_class": SensorStateClass.MEASUREMENT,
                },
                "cur_temperature_underside": {
                    "device_class": SensorDeviceClass.TEMPERATURE,
                    "unit_of_measurement": UnitOfTemperature.CELSIUS,
                    "state_class": SensorStateClass.MEASUREMENT,
                },
                "work_hour": {
                    "device_class": SensorDeviceClass.DURATION,
                    "unit_of_measurement": UnitOfTime.HOURS,
                    "state_class": SensorStateClass.MEASUREMENT,
                },
                "work_minute": {
                    "device_class": SensorDeviceClass.DURATION,
                    "unit_of_measurement": UnitOfTime.MINUTES,
                    "state_class": SensorStateClass.MEASUREMENT,
                },
                "work_second": {
                    "device_class": SensorDeviceClass.DURATION,
                    "unit_of_measurement": UnitOfTime.SECONDS,
                    "state_class": SensorStateClass.MEASUREMENT,
                },
                "pre_heat": {
                    "icon": "mdi:radiator",
                },
            },
        },
    }
}
