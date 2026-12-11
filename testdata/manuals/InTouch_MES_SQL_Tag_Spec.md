# InTouch HMI & MES SQL Interface Specification (Rev 3.1)

## 1. Architecture Overview

This specification defines the deterministic runtime bindings connecting the PlantLine Supervisory HMI (Wonderware InTouch `TagExport.csv`), C# line supervisor (`Conveyor.cs`), TwinCAT 3 PLC (`PlantLine_PLC`), and the MySQL MES database (`schema.sql`). See Section 2.1 for discrete PLC-to-HMI alarm tag bindings and Section 3.2 for MySQL historical logging rules.

## 2. Supervisory Tag Bindings

### 2.1 PLC to InTouch HMI Tag Mapping

| InTouch Tag | AccessName | PLC / Block Reference | Engineering Role | Reset Authority |
| :--- | :--- | :--- | :--- | :--- |
| `PumpRunning` | `PLC1` | `FB_Pump` | Centrifugal feed pump running status | Automatic on stop |
| `HighLevelAlarm` | `PLC1` | `FB_Sensor_Discrete` / `FB_AlarmManager` | Surge hopper high level trip | Operator Ack (`GVL_Alarms.bGlobalAck`) |
| `FaultCode` | `PLC1` | `GVL_Alarms.aAlarms` | Active drive or robot fault word | `FB_AlarmManager.AcknowledgeAll` |
| `BatchCount` | `PLC1` | `GVL_Plant.udiBottlesFilled` | Completed shift batch counter | Shift rollover |
| `RecipeNumber` | `PLC1` | `FB_RecipeManager` | Active CIP / Bottling recipe ID | `PRG_Filler` |
| `LineFlow` | `PLC1` | `FB_Totalizer` | Filtered header flow (L/min) | N/A |

### 2.2 C# Line Supervisor Integration

The `.NET` host class `Conveyor` (`testdata/csharp/Conveyor.cs`) subscribes to state transitions from `FB_Conveyor` over Beckhoff ADS port 851 and synchronizes operator status displays. When `bJammed` asserts on `FB_Conveyor`, `Conveyor.Start()` is inhibited until `FaultCode` returns to `0`. See Section 3.2 for database audit persistence.

## 3. MySQL MES Schema & Fault Persistence

### 3.1 Production & Batch Tables

Production orders and equipment assignments are tracked in the `line` and `batch` tables (`testdata/sql/schema.sql`), summarized by the `active_batches` SQL view where `quantity > 0`.

### 3.2 Alarm History Logging (`alarm_log`)

Every critical fault latched in `GVL_Alarms` (including `SRVO-062`, `SYST-045`, and `0x7300` reported by `FB_Vfd`) is written into the MySQL table `plant`.`alarm_log` (`code`, `message`). Clearing `GVL_Alarms.bGlobalAck` in `FB_AlarmManager` requires `HighLevelAlarm` and physical interlocks in `FB_Interlock` to clear first. See Section 2.1 for operator acknowledgement tags.
