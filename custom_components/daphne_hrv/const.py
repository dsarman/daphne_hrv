"""Constants for the 2VV Daphne HRV integration."""

from __future__ import annotations

from typing import Final

DOMAIN: Final = "daphne_hrv"
MANUFACTURER: Final = "2VV"
MODEL: Final = "Daphne (AirGENIO)"

DEFAULT_NAME: Final = "Daphne HRV"
DEFAULT_PORT: Final = 502
DEFAULT_SLAVE: Final = 1
DEFAULT_SCAN_INTERVAL: Final = 30  # seconds

CONF_SLAVE: Final = "slave"

# ─────────────────────────────────────────────────────────────────────────────
# Modbus register map — wire (0-based) addresses, as pymodbus takes them.
#
# Source: 2VV "MODBUS_AHU_AC_V5_FW132_133.xlsx". That document is 1-based, so
# wire address = document address − 1 in every block (checked on a live unit:
# Language reads at 20999, the IP address at 16007-16010). Each register below
# names its document address and label.
#
# The document covers two products: STATUS_AHU (doc 15000+) is the ventilation
# unit, STATUS_AC (doc 18000+) the air-curtain view of the same controller. A
# Daphne is an AHU, so every input register is taken from the AHU block; the
# 18k block is no longer read. (Up to 0.4.2 several entities read 18k registers
# under AHU names: "heater output" was TempOutsideBMS, "filter wear" a dummy
# register, "error word" a reserved one, "sensor status" the digital inputs.)
#
# The document gives no data types or scaling. Measured on a live unit:
# temperatures are int16 in 0.1 °C, the setpoint is whole °C, percentages are
# plain 0-100, the fan demand is 0-1000 ‰.
# ─────────────────────────────────────────────────────────────────────────────

# Input registers (function code 0x04, read-only), STATUS_AHU block
REG_ERROR_WORD: Final = 15001  # doc 15002 "Software error1" (bitmask)
REG_ERROR_WORD_2: Final = 15002  # doc 15003 "Software error2" (bitmask)
REG_SENSOR_STATUS: Final = 15003  # doc 15004 "Sensor status1" (bit set = sensor error)
REG_SENSOR_STATUS_2: Final = 15004  # doc 15005 "Sensor status2"
REG_STATUS_WORD: Final = 15007  # doc 15008 "Output Status1" (digital outputs)
REG_OUTDOOR_TEMP: Final = 15016  # doc 15017 TempEXT1 — outdoor air entering the unit
# TempEXT2 is the fresh air AFTER the heat exchanger and BEFORE the post-heater.
# Up to 0.4.2 this register was exposed as "exhaust". Measured with the unit
# running at outdoor −0.3 °C: EXT2 17.8, supply (EXT3) settling on the 24 °C
# setpoint with the post-heater at 8-10 %, extract (INT1) 21.5, INT2 3.0 — the
# fresh stream gains 18.1 K (EXT1→EXT2), the extract stream loses 18.5 K
# (INT1→INT2).
REG_FRESH_AIR_TEMP: Final = 15017  # doc 15018 TempEXT2
REG_SUPPLY_TEMP: Final = 15018  # doc 15019 TempEXT3 — supply into the house
REG_EXTRACT_TEMP: Final = 15021  # doc 15022 TempINT1 — extract from the rooms
# The document only calls this "TempINT2"; exhaust is inferred from the heat
# balance above, not yet compared with the AirGENIO panel.
REG_EXHAUST_TEMP: Final = 15022  # doc 15023 TempINT2 — exhaust leaving the house
REG_WATER_RETURN_TEMP: Final = 15024  # doc 15025 TempWOut (module B, water heater only)
REG_ROOM_TEMP: Final = 15025  # doc 15026 TempRoom (reads −43.9 when no CT-ROOM is fitted)
REG_PREHEATER_OUTPUT: Final = 15035  # doc 15036 PowerPreheater1, 0-100 %
REG_HEATER_OUTPUT: Final = 15037  # doc 15038 PowerPostheater1, 0-100 %
REG_BYPASS_POSITION: Final = 15040  # doc 15041 BypassPossition, 0-100 %
REG_FILTER_CONDITION: Final = 15043  # doc 15044 InletFilterPercent, 0-100 %
REG_FILTER_WEAR: Final = 15044  # doc 15045 OutletFilterPercent, 0-100 %

# Holding registers (function code 0x03 read / 0x06 write)
REG_POWER: Final = 21000  # doc 21001 SwitchON: 0=off, 1=on
REG_FAN_SPEED: Final = 21001  # doc 21002 AirFlowManual: ‰ in MANUAL mode (we expose %)
REG_TEMP_SETPOINT: Final = 21002  # doc 21003 Temperature: whole °C
# The unit's "Nobody" (unoccupied) mode, not a night mode. The entity key stays
# `night_mode` so existing entity IDs survive.
REG_NOBODY_MODE: Final = 21009  # doc 21010 NoBodyMode: 0=off, 1=on
REG_TEMP_SENSOR_SELECTION: Final = 25008  # doc 25009: 0=supply, 1=extract, 2=room
REG_FILTER_HOURS: Final = 25018  # doc 25019 FilterWoringHours
REG_FILTER_HOURS_LIMIT: Final = 25019  # doc 25020 FilterMaxHours

# ─────────────────────────────────────────────────────────────────────────────
# Bulk read configuration — three contiguous blocks per cycle:
#   - Input 15k:    15001..15044 (44 regs)
#   - Holding 21k:  21000..21009 (10 regs)
#   - Holding 25k:  25008..25019 (12 regs)
# A read that STARTS below a block's first register (14999, 20999, 24999) is
# answered with exception 2, so never widen a block downwards past those.
# ─────────────────────────────────────────────────────────────────────────────

INPUT_BLOCK_15K_START: Final = 15001
INPUT_BLOCK_15K_COUNT: Final = 44

HOLDING_BLOCK_21K_START: Final = 21000
HOLDING_BLOCK_21K_COUNT: Final = 10

HOLDING_BLOCK_25K_START: Final = 25008
HOLDING_BLOCK_25K_COUNT: Final = 12

# ─────────────────────────────────────────────────────────────────────────────
# "Output Status1" (doc 15008) bits. Bit 2 is verified on a live unit (the word
# reads 7 = both flaps open + run while running, 0 when off). The other names
# are the document's AHU labels.
# ─────────────────────────────────────────────────────────────────────────────

STATUS_BIT_RUNNING: Final = 1 << 2  # Status_DO_3_Run_indication — verified
STATUS_BIT_WATER_PUMP: Final = 1 << 3  # Status_DO_4_Water_pump (module A)
STATUS_BIT_EXCHANGER_HEATING: Final = 1 << 4  # Status_DO_5_Heat_cool
STATUS_BIT_ERROR_INDICATION: Final = 1 << 5  # Status_DO_6_Error (module B)

# "Sensor status1" (doc 15004) bits; set = sensor error.
SENSOR_STATUS_BIT_OUTDOOR: Final = 1 << 0  # TempEXT1St
SENSOR_STATUS_BIT_FRESH_AIR: Final = 1 << 1  # TempEXT2St
SENSOR_STATUS_BIT_SUPPLY: Final = 1 << 2  # TempEXT3St
SENSOR_STATUS_BIT_EXTRACT: Final = 1 << 5  # TempINT1St
SENSOR_STATUS_BIT_EXHAUST: Final = 1 << 6  # TempINT2St
SENSOR_STATUS_BIT_WATER_RETURN: Final = 1 << 8  # TempWOutSt (module B)
SENSOR_STATUS_BIT_ROOM: Final = 1 << 9  # TempRoomSt
# "Sensor status2" (doc 15005) bits.
SENSOR_STATUS_2_BIT_BMS: Final = 1 << 2  # OutsideTempSensorBmsSt

# The document allows 0-2 only. 0.4.2 also offered 3 ("thermostat") and
# 4 ("room BMS") from the TapHome template; they are out of the documented
# range for an AHU, so they are no longer written.
TEMP_SENSOR_SELECTION_SUPPLY: Final = 0
TEMP_SENSOR_SELECTION_EXTRACT: Final = 1
TEMP_SENSOR_SELECTION_ROOM: Final = 2

TEMP_SENSOR_SELECTION_OPTIONS: Final[dict[int, str]] = {
    TEMP_SENSOR_SELECTION_SUPPLY: "supply_duct",
    TEMP_SENSOR_SELECTION_EXTRACT: "extract_duct",
    TEMP_SENSOR_SELECTION_ROOM: "room",
}

# Coordinator data keys (kept in one place to avoid typos across platforms).
DATA_STATUS_WORD: Final = "status_word"
DATA_ERROR_WORD: Final = "error_word"
DATA_ERROR_WORD_2: Final = "error_word_2"
DATA_SENSOR_STATUS: Final = "sensor_status"
DATA_SENSOR_STATUS_2: Final = "sensor_status_2"
DATA_BYPASS_POSITION: Final = "bypass_position"
DATA_OUTDOOR_TEMP: Final = "outdoor_temp"
DATA_EXHAUST_TEMP: Final = "exhaust_temp"
DATA_FRESH_AIR_TEMP: Final = "fresh_air_temp"
DATA_SUPPLY_TEMP: Final = "supply_temp"
DATA_EXTRACT_TEMP: Final = "extract_temp"
DATA_WATER_RETURN_TEMP: Final = "water_return_temp"
DATA_ROOM_TEMP: Final = "room_temp"
DATA_HEATER_OUTPUT: Final = "heater_output"
DATA_PREHEATER_OUTPUT: Final = "preheater_output"
DATA_FILTER_CONDITION: Final = "filter_condition"
DATA_FILTER_WEAR: Final = "filter_wear"
DATA_POWER: Final = "power"
DATA_FAN_SPEED: Final = "fan_speed"
DATA_TEMP_SETPOINT: Final = "temp_setpoint"
DATA_NIGHT_MODE: Final = "night_mode"
DATA_TEMP_SENSOR_SELECTION: Final = "temp_sensor_selection"
DATA_FILTER_HOURS: Final = "filter_hours"
DATA_FILTER_HOURS_LIMIT: Final = "filter_hours_limit"

# doc 21003 / 25009: 15 °C is the lower limit for every control sensor. The upper
# limit is 45 (supply duct) or 30 (extract, room); 30 is also this unit's own
# SupplyDuctTempMax (doc 20034), so 30 is kept for all three.
MIN_TEMP_SETPOINT: Final = 15
MAX_TEMP_SETPOINT: Final = 30

MIN_FAN_SPEED_PERCENT: Final = 20
MAX_FAN_SPEED_PERCENT: Final = 100
# The unit's own controller only offers whole tens, so HA does the same.
FAN_SPEED_STEP_PERCENT: Final = 10
