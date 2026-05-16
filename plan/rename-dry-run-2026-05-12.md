---
date: 2026-05-12
project: TA-F / FILE-MANAGER
status: ✅ 已执行 (2026-05-12)
target: /Volumes/Fakeart/文件传输/folder/
folders_count: 64
rule: 产品名_变体_类型_容量（全大写、下划线分隔）
---

# `/Volumes/Fakeart/文件传输/folder/` 重命名 Dry-run

## 🎯 规则

`[产品名]_[变体]_[类型]_[容量]` — 全大写、下划线分隔。
丢弃：`sdj` 前缀、版本号、日期、状态（release/re-release）、市场代码（INTL/REG/GLOBAL/sephora/ulta/International）、BO 编号、upc 标记。

## ⚠️ 冲突总览

严格按规则映射，**11 组撞名，影响 35 个文件夹**（占 55%）。如果直接执行，后改的会覆盖先改的，**严重丢数据**。

| 撞名组 | 目标名 | 涉及文件夹数 | 区分字段 |
|---|---|---|---|
| 1 | `CHEIROSA_INTENSE_MIST_30ML` | 4 | 香号 59/62/74/91 |
| 2 | `CHEIROSA_INTENSE_MIST_90ML` | 4 | 香号 59/62/74/91 |
| 3 | `CHEIROSA_MIST_240ML` | 2 | 香号 62/91 |
| 4 | `CHEIROSA_MIST_90ML` | 2 | 香号 40/62 |
| 5 | `CHEIROSA_CANDLE_PRIMARY_8OZ` | 3 | 香号 40/59/62 |
| 6 | `BADALADA_BODY_100ML` | 3 | 版本 39/48/62 |
| 7 | `LEAVE_IN_CONDITIONER_210ML` | 3 | 香号 59/62/68 |
| 8 | `LEAVE_IN_CONDITIONER_60ML` | 3 | 香号 59/62/68 |
| 9 | `JELLY_BALM_PERFUME` (无容量) | 5 | 香号 40/48/59/62/68 |
| 10 | `MENS_MIST_30ML` | 2 | 编号 7/10 |
| 11 | `MENS_MIST_90ML` | 2 | 编号 07/10 |
| 12 | `BRAZILIAN_KISS_PRIMARY` (无容量) | 4 | 无版本/版本 39/48/68 |

## 💡 推荐：含香号/版本的撞名组，加入 SKU 数字作为第 5 段区分

例如 `CHEIROSA_INTENSE_MIST_62_30ML`，仍然全大写下划线，只是多一段。
这样 64 → 64 全部唯一，零数据丢失。

下方对照表列出"严格版"和"加 SKU 版"两列供你选择。

---

## 📋 完整对照表（64 行）

| #   | 旧名                                                          | 严格新名                                    | 加 SKU 新名                       | ⚠️                  |
| --- | ----------------------------------------------------------- | --------------------------------------- | ------------------------------ | ------------------- |
| 1   | sdj_100mL_39_body_badalada_INTL_10_23_25_release            | BADALADA_BODY_100ML                     | BADALADA_BODY_39_100ML         | 撞6                  |
| 2   | sdj_100mL_48_body_badalada_INTL_11_03_25_release            | BADALADA_BODY_100ML                     | BADALADA_BODY_48_100ML         | 撞6                  |
| 3   | sdj_100mL_62_body_badalada_INTL_03_09_26_release            | BADALADA_BODY_100ML                     | BADALADA_BODY_62_100ML         | 撞6                  |
| 4   | sdj_1L_joia_conditioner_improved formula_05_06_24_release   | JOIA_CONDITIONER_IMPROVED_FORMULA_1L    | 同左                             |                     |
| 5   | sdj_1L_joia_shampoo_improved formula_05_06_24_release       | JOIA_SHAMPOO_IMPROVED_FORMULA_1L        | 同左                             |                     |
| 6   | sdj_210mL_59_leave_in_conditioner_11_06_25_release          | LEAVE_IN_CONDITIONER_210ML              | LEAVE_IN_CONDITIONER_59_210ML  | 撞7                  |
| 7   | sdj_210mL_62_leave_in_conditioner_11_12_25_release          | LEAVE_IN_CONDITIONER_210ML              | LEAVE_IN_CONDITIONER_62_210ML  | 撞7                  |
| 8   | sdj_210mL_68_leave_in_conditioner_11_06_25_release          | LEAVE_IN_CONDITIONER_210ML              | LEAVE_IN_CONDITIONER_68_210ML  | 撞7                  |
| 9   | sdj_240mL_bbc_glass_luxe_jar_10_23_25_release               | BBC_GLASS_LUXE_JAR_240ML                | 同左                             |                     |
| 10  | sdj_240mL_bum_bum_cream_jar_05_05_23_release                | BUM_BUM_CREAM_JAR_240ML                 | 同左                             |                     |
| 11  | sdj_240mL_cheirosa_mist_62_REG_07_30_25_release             | CHEIROSA_MIST_240ML                     | CHEIROSA_MIST_62_240ML         | 撞3                  |
| 12  | sdj_240mL_cheirosa_mist_91_REG_07_11_25_release             | CHEIROSA_MIST_240ML                     | CHEIROSA_MIST_91_240ML         | 撞3                  |
| 13  | sdj_240mL_delicia_cream_jar_upc_05_16_23_release            | DELICIA_CREAM_JAR_240ML                 | 同左                             |                     |
| 14  | sdj_295mL_joia_conditioner_improved formula_9_27_23_release | JOIA_CONDITIONER_IMPROVED_FORMULA_295ML | 同左                             |                     |
| 15  | sdj_295mL_joia_shampoo_improved formula_9_27_23_release     | JOIA_SHAMPOO_IMPROVED_FORMULA_295ML     | 同左                             |                     |
| 16  | sdj_30mL_cheirosa_intense_mist_74_04_15_26_release          | CHEIROSA_INTENSE_MIST_30ML              | CHEIROSA_INTENSE_MIST_74_30ML  | 撞1                  |
| 17  | sdj_30mL_cheirosa_intense_mist_91_04_17_26_release          | CHEIROSA_INTENSE_MIST_30ML              | CHEIROSA_INTENSE_MIST_91_30ML  | 撞1                  |
| 18  | sdj_30mL_cheirosa_mist_59_REG_08_07_25_release              | CHEIROSA_MIST_30ML                      | CHEIROSA_MIST_59_30ML          |                     |
| 19  | sdj_30mL_mens_mist_10_BO170200_05_06_26_release             | MENS_MIST_30ML                          | MENS_MIST_10_30ML              | 撞10                 |
| 20  | sdj_30mL_mens_mist_7_BO171300_05_06_26_release              | MENS_MIST_30ML                          | MENS_MIST_7_30ML               | 撞10                 |
| 21  | sdj_30ml_Cheirosa_intense_mist_59_04_16_26_release          | CHEIROSA_INTENSE_MIST_30ML              | CHEIROSA_INTENSE_MIST_59_30ML  | 撞1 (参考样本)           |
| 22  | sdj_30ml_Cheirosa_intense_mist_62_04_16_26_release          | CHEIROSA_INTENSE_MIST_30ML              | CHEIROSA_INTENSE_MIST_62_30ML  | 撞1                  |
| 23  | sdj_385mL_body_wash_beija_flor_08_09_23_release             | BEIJA_FLOR_BODY_WASH_385ML              | 同左                             |                     |
| 24  | sdj_385mL_body_wash_brazilian_play_REG_05_06_25_release     | BRAZILIAN_PLAY_BODY_WASH_385ML          | 同左                             |                     |
| 25  | sdj_400mL_body_badalada_REG_02_28_25_release                | BADALADA_BODY_400ML                     | 同左                             |                     |
| 26  | sdj_40_jelly_balm_perfume_08_12_25_release                  | JELLY_BALM_PERFUME (⚠️无容量)              | JELLY_BALM_PERFUME_40          | 撞9                  |
| 27  | sdj_48_jelly_balm_perfume_08_12_25_release                  | JELLY_BALM_PERFUME (⚠️无容量)              | JELLY_BALM_PERFUME_48          | 撞9                  |
| 28  | sdj_50mL_bom_dia_cream_jar_REG_04_10_25_re-release          | BOM_DIA_CREAM_JAR_50ML                  | 同左                             |                     |
| 29  | sdj_50mL_bum_bum_cream_jar_REG_10_24_25_release             | BUM_BUM_CREAM_JAR_50ML                  | 同左                             |                     |
| 30  | sdj_50mL_delicia_cream_jar_REG_04_09_25_re-release          | DELICIA_CREAM_JAR_50ML                  | 同左                             |                     |
| 31  | sdj_58ml_hair_oil_primary_12_19_23_release                  | HAIR_OIL_PRIMARY_58ML                   | 同左                             |                     |
| 32  | sdj_59_jelly_balm_perfume_08_12_25_release                  | JELLY_BALM_PERFUME (⚠️无容量)              | JELLY_BALM_PERFUME_59          | 撞9                  |
| 33  | sdj_60mL_59_leave_in_conditioner_12_11_25_re-relase         | LEAVE_IN_CONDITIONER_60ML               | LEAVE_IN_CONDITIONER_59_60ML   | 撞8 (原拼写错 re-relase) |
| 34  | sdj_60mL_62_leave_in_conditioner_12_11_25_re-release        | LEAVE_IN_CONDITIONER_60ML               | LEAVE_IN_CONDITIONER_62_60ML   | 撞8                  |
| 35  | sdj_60mL_68_leave_in_conditioner_12_11_25_re-release        | LEAVE_IN_CONDITIONER_60ML               | LEAVE_IN_CONDITIONER_68_60ML   | 撞8                  |
| 36  | sdj_62_jelly_balm_perfume_08_12_25_release                  | JELLY_BALM_PERFUME (⚠️无容量)              | JELLY_BALM_PERFUME_62          | 撞9                  |
| 37  | sdj_68_jelly_balm_perfume_08_12_25_release                  | JELLY_BALM_PERFUME (⚠️无容量)              | JELLY_BALM_PERFUME_68          | 撞9                  |
| 38  | sdj_75mL_62_body_badalada_INTL_03_09_26_release             | BADALADA_BODY_75ML                      | BADALADA_BODY_62_75ML          |                     |
| 39  | sdj_8oz_cheirosa_40_candle_primary_12_26_25_release         | CHEIROSA_CANDLE_PRIMARY_8OZ             | CHEIROSA_40_CANDLE_PRIMARY_8OZ | 撞5                  |
| 40  | sdj_8oz_cheirosa_59_candle_primary_12_26_25_release         | CHEIROSA_CANDLE_PRIMARY_8OZ             | CHEIROSA_59_CANDLE_PRIMARY_8OZ | 撞5                  |
| 41  | sdj_8oz_cheirosa_62_candle_primary_12_26_25_release         | CHEIROSA_CANDLE_PRIMARY_8OZ             | CHEIROSA_62_CANDLE_PRIMARY_8OZ | 撞5                  |
| 42  | sdj_90mL_body_wash_brazilian_play_REG_03_24_25_release      | BRAZILIAN_PLAY_BODY_WASH_90ML           | 同左                             |                     |
| 43  | sdj_90mL_cheirosa_intense_mist_59_04_15_26_release          | CHEIROSA_INTENSE_MIST_90ML              | CHEIROSA_INTENSE_MIST_59_90ML  | 撞2                  |
| 44  | sdj_90mL_cheirosa_intense_mist_62_04_16_26_release          | CHEIROSA_INTENSE_MIST_90ML              | CHEIROSA_INTENSE_MIST_62_90ML  | 撞2                  |
| 45  | sdj_90mL_cheirosa_intense_mist_74_04_16_26_release          | CHEIROSA_INTENSE_MIST_90ML              | CHEIROSA_INTENSE_MIST_74_90ML  | 撞2                  |
| 46  | sdj_90mL_cheirosa_intense_mist_91_04_17_26_release          | CHEIROSA_INTENSE_MIST_90ML              | CHEIROSA_INTENSE_MIST_91_90ML  | 撞2                  |
| 47  | sdj_90mL_cheirosa_mist_40_08_12_24_re-release               | CHEIROSA_MIST_90ML                      | CHEIROSA_MIST_40_90ML          | 撞4                  |
| 48  | sdj_90mL_cheirosa_mist_62_05_31_24_re_release               | CHEIROSA_MIST_90ML                      | CHEIROSA_MIST_62_90ML          | 撞4                  |
| 49  | sdj_90mL_delicia_drench_shower oil_REG_03_24_25_release     | DELICIA_DRENCH_SHOWER_OIL_90ML          | 同左                             |                     |
| 50  | sdj_90mL_mens_mist_07_BO170700_05_06_26_release             | MENS_MIST_90ML                          | MENS_MIST_07_90ML              | 撞11                 |
| 51  | sdj_90mL_mens_mist_10_BO169700_05_06_26_release             | MENS_MIST_90ML                          | MENS_MIST_10_90ML              | 撞11                 |
| 52  | sdj_90mL_seasonal_mist_2025_leite_cafe_12_22_25_release     | SEASONAL_MIST_2025_LEITE_CAFE_90ML      | 同左                             |                     |
| 53  | sdj_90mL_seasonal_mist_2025_leite_nectar_12_22_25_release   | SEASONAL_MIST_2025_LEITE_NECTAR_90ML    | 同左                             |                     |
| 54  | sdj_brazilian_Kiss_primary_02_26_24_release                 | BRAZILIAN_KISS_PRIMARY (⚠️无容量)          | BRAZILIAN_KISS_PRIMARY         | 撞12                 |
| 55  | sdj_brazilian_kiss_primary_39_04_17_26_release              | BRAZILIAN_KISS_PRIMARY (⚠️无容量)          | BRAZILIAN_KISS_PRIMARY_39      | 撞12                 |
| 56  | sdj_brazilian_kiss_primary_48_04_17_26_release              | BRAZILIAN_KISS_PRIMARY (⚠️无容量)          | BRAZILIAN_KISS_PRIMARY_48      | 撞12                 |
| 57  | sdj_brazilian_kiss_primary_68_04_17_26_release              | BRAZILIAN_KISS_PRIMARY (⚠️无容量)          | BRAZILIAN_KISS_PRIMARY_68      | 撞12                 |
| 58  | sdj_discovery_mists_set_25_International_06_25_24_release   | DISCOVERY_MISTS_SET_INTERNATIONAL       | 同左                             |                     |
| 59  | sdj_discovery_mists_set_25_sephora_06_25_24_release         | DISCOVERY_MISTS_SET_SEPHORA             | 同左                             |                     |
| 60  | sdj_discovery_mists_set_25_ulta_yellow_06_25_24_release     | DISCOVERY_MISTS_SET_ULTA_YELLOW         | 同左                             |                     |
| 61  | sdj_jelly_balm_mist_gift_set_carton_GLOBAL_01_28_26_release | JELLY_BALM_MIST_GIFT_SET_CARTON (⚠️无容量) | 同左                             |                     |
| 62  | sdj_jetset_59_REG_09_10_25_release                          | JETSET (⚠️无容量/无类型)                      | JETSET_59                      |                     |
| 63  | sdj_jetset_bum_bum_REG_02_09_26_re-release                  | JETSET_BUM_BUM (⚠️无容量)                  | 同左                             |                     |
| 64  | sdj_jetset_hydrating_62_01_07_26_release                    | JETSET_HYDRATING (⚠️无容量)                | JETSET_HYDRATING_62            |                     |

---

---

## ✅ 用户最终确认规则（2026-05-12）

> SKU/香号、市场代码（INTL/REG/GLOBAL/sephora/ulta/International）、年份/批次 **全部保留**；无容量的文件夹**保持无容量**。

**丢弃**：`sdj` 前缀、日期（MM_DD_YY）、状态（release/re-release/re_release/re-relase）、BO 编号（BO\d+）、upc 标记
**保留**：产品名、变体、类型、SKU/香号、市场代码、年份、容量
**顺序**：原始词序（去掉丢弃项后），把"容量"移到最后；全大写；空格 → 下划线

冲突检查：**64 → 64 全部唯一，零冲突**。

## 📋 最终对照表（按用户规则）

| #   | 旧名                                                          | 最终新名                                    |     |
| --- | ----------------------------------------------------------- | --------------------------------------- | --- |
| 1   | sdj_100mL_39_body_badalada_INTL_10_23_25_release            | 39_BODY_BADALADA_INTL_100ML             |     |
| 2   | sdj_100mL_48_body_badalada_INTL_11_03_25_release            | 48_BODY_BADALADA_INTL_100ML             |     |
| 3   | sdj_100mL_62_body_badalada_INTL_03_09_26_release            | 62_BODY_BADALADA_INTL_100ML             |     |
| 4   | sdj_1L_joia_conditioner_improved formula_05_06_24_release   | JOIA_CONDITIONER_IMPROVED_FORMULA_1L    |     |
| 5   | sdj_1L_joia_shampoo_improved formula_05_06_24_release       | JOIA_SHAMPOO_IMPROVED_FORMULA_1L        |     |
| 6   | sdj_210mL_59_leave_in_conditioner_11_06_25_release          | 59_LEAVE_IN_CONDITIONER_210ML           |     |
| 7   | sdj_210mL_62_leave_in_conditioner_11_12_25_release          | 62_LEAVE_IN_CONDITIONER_210ML           |     |
| 8   | sdj_210mL_68_leave_in_conditioner_11_06_25_release          | 68_LEAVE_IN_CONDITIONER_210ML           |     |
| 9   | sdj_240mL_bbc_glass_luxe_jar_10_23_25_release               | BBC_GLASS_LUXE_JAR_240ML                |     |
| 10  | sdj_240mL_bum_bum_cream_jar_05_05_23_release                | BUM_BUM_CREAM_JAR_240ML                 |     |
| 11  | sdj_240mL_cheirosa_mist_62_REG_07_30_25_release             | CHEIROSA_MIST_62_REG_240ML              |     |
| 12  | sdj_240mL_cheirosa_mist_91_REG_07_11_25_release             | CHEIROSA_MIST_91_REG_240ML              |     |
| 13  | sdj_240mL_delicia_cream_jar_upc_05_16_23_release            | DELICIA_CREAM_JAR_240ML                 |     |
| 14  | sdj_295mL_joia_conditioner_improved formula_9_27_23_release | JOIA_CONDITIONER_IMPROVED_FORMULA_295ML |     |
| 15  | sdj_295mL_joia_shampoo_improved formula_9_27_23_release     | JOIA_SHAMPOO_IMPROVED_FORMULA_295ML     |     |
| 16  | sdj_30mL_cheirosa_intense_mist_74_04_15_26_release          | CHEIROSA_INTENSE_MIST_74_30ML           |     |
| 17  | sdj_30mL_cheirosa_intense_mist_91_04_17_26_release          | CHEIROSA_INTENSE_MIST_91_30ML           |     |
| 18  | sdj_30mL_cheirosa_mist_59_REG_08_07_25_release              | CHEIROSA_MIST_59_REG_30ML               |     |
| 19  | sdj_30mL_mens_mist_10_BO170200_05_06_26_release             | MENS_MIST_10_30ML                       |     |
| 20  | sdj_30mL_mens_mist_7_BO171300_05_06_26_release              | MENS_MIST_7_30ML                        |     |
| 21  | sdj_30ml_Cheirosa_intense_mist_59_04_16_26_release          | CHEIROSA_INTENSE_MIST_59_30ML           |     |
| 22  | sdj_30ml_Cheirosa_intense_mist_62_04_16_26_release          | CHEIROSA_INTENSE_MIST_62_30ML           |     |
| 23  | sdj_385mL_body_wash_beija_flor_08_09_23_release             | BODY_WASH_BEIJA_FLOR_385ML              |     |
| 24  | sdj_385mL_body_wash_brazilian_play_REG_05_06_25_release     | BODY_WASH_BRAZILIAN_PLAY_REG_385ML      |     |
| 25  | sdj_400mL_body_badalada_REG_02_28_25_release                | BODY_BADALADA_REG_400ML                 |     |
| 26  | sdj_40_jelly_balm_perfume_08_12_25_release                  | 40_JELLY_BALM_PERFUME                   |     |
| 27  | sdj_48_jelly_balm_perfume_08_12_25_release                  | 48_JELLY_BALM_PERFUME                   |     |
| 28  | sdj_50mL_bom_dia_cream_jar_REG_04_10_25_re-release          | BOM_DIA_CREAM_JAR_REG_50ML              |     |
| 29  | sdj_50mL_bum_bum_cream_jar_REG_10_24_25_release             | BUM_BUM_CREAM_JAR_REG_50ML              |     |
| 30  | sdj_50mL_delicia_cream_jar_REG_04_09_25_re-release          | DELICIA_CREAM_JAR_REG_50ML              |     |
| 31  | sdj_58ml_hair_oil_primary_12_19_23_release                  | HAIR_OIL_PRIMARY_58ML                   |     |
| 32  | sdj_59_jelly_balm_perfume_08_12_25_release                  | 59_JELLY_BALM_PERFUME                   |     |
| 33  | sdj_60mL_59_leave_in_conditioner_12_11_25_re-relase         | 59_LEAVE_IN_CONDITIONER_60ML            |     |
| 34  | sdj_60mL_62_leave_in_conditioner_12_11_25_re-release        | 62_LEAVE_IN_CONDITIONER_60ML            |     |
| 35  | sdj_60mL_68_leave_in_conditioner_12_11_25_re-release        | 68_LEAVE_IN_CONDITIONER_60ML            |     |
| 36  | sdj_62_jelly_balm_perfume_08_12_25_release                  | 62_JELLY_BALM_PERFUME                   |     |
| 37  | sdj_68_jelly_balm_perfume_08_12_25_release                  | 68_JELLY_BALM_PERFUME                   |     |
| 38  | sdj_75mL_62_body_badalada_INTL_03_09_26_release             | 62_BODY_BADALADA_INTL_75ML              |     |
| 39  | sdj_8oz_cheirosa_40_candle_primary_12_26_25_release         | CHEIROSA_40_CANDLE_PRIMARY_8OZ          |     |
| 40  | sdj_8oz_cheirosa_59_candle_primary_12_26_25_release         | CHEIROSA_59_CANDLE_PRIMARY_8OZ          |     |
| 41  | sdj_8oz_cheirosa_62_candle_primary_12_26_25_release         | CHEIROSA_62_CANDLE_PRIMARY_8OZ          |     |
| 42  | sdj_90mL_body_wash_brazilian_play_REG_03_24_25_release      | BODY_WASH_BRAZILIAN_PLAY_REG_90ML       |     |
| 43  | sdj_90mL_cheirosa_intense_mist_59_04_15_26_release          | CHEIROSA_INTENSE_MIST_59_90ML           |     |
| 44  | sdj_90mL_cheirosa_intense_mist_62_04_16_26_release          | CHEIROSA_INTENSE_MIST_62_90ML           |     |
| 45  | sdj_90mL_cheirosa_intense_mist_74_04_16_26_release          | CHEIROSA_INTENSE_MIST_74_90ML           |     |
| 46  | sdj_90mL_cheirosa_intense_mist_91_04_17_26_release          | CHEIROSA_INTENSE_MIST_91_90ML           |     |
| 47  | sdj_90mL_cheirosa_mist_40_08_12_24_re-release               | CHEIROSA_MIST_40_90ML                   |     |
| 48  | sdj_90mL_cheirosa_mist_62_05_31_24_re_release               | CHEIROSA_MIST_62_90ML                   |     |
| 49  | sdj_90mL_delicia_drench_shower oil_REG_03_24_25_release     | DELICIA_DRENCH_SHOWER_OIL_REG_90ML      |     |
| 50  | sdj_90mL_mens_mist_07_BO170700_05_06_26_release             | MENS_MIST_07_90ML                       |     |
| 51  | sdj_90mL_mens_mist_10_BO169700_05_06_26_release             | MENS_MIST_10_90ML                       |     |
| 52  | sdj_90mL_seasonal_mist_2025_leite_cafe_12_22_25_release     | SEASONAL_MIST_2025_LEITE_CAFE_90ML      |     |
| 53  | sdj_90mL_seasonal_mist_2025_leite_nectar_12_22_25_release   | SEASONAL_MIST_2025_LEITE_NECTAR_90ML    |     |
| 54  | sdj_brazilian_Kiss_primary_02_26_24_release                 | BRAZILIAN_KISS_PRIMARY                  |     |
| 55  | sdj_brazilian_kiss_primary_39_04_17_26_release              | BRAZILIAN_KISS_PRIMARY_39               |     |
| 56  | sdj_brazilian_kiss_primary_48_04_17_26_release              | BRAZILIAN_KISS_PRIMARY_48               |     |
| 57  | sdj_brazilian_kiss_primary_68_04_17_26_release              | BRAZILIAN_KISS_PRIMARY_68               |     |
| 58  | sdj_discovery_mists_set_25_International_06_25_24_release   | DISCOVERY_MISTS_SET_25_INTERNATIONAL    |     |
| 59  | sdj_discovery_mists_set_25_sephora_06_25_24_release         | DISCOVERY_MISTS_SET_25_SEPHORA          |     |
| 60  | sdj_discovery_mists_set_25_ulta_yellow_06_25_24_release     | DISCOVERY_MISTS_SET_25_ULTA_YELLOW      |     |
| 61  | sdj_jelly_balm_mist_gift_set_carton_GLOBAL_01_28_26_release | JELLY_BALM_MIST_GIFT_SET_CARTON_GLOBAL  |     |
| 62  | sdj_jetset_59_REG_09_10_25_release                          | JETSET_59_REG                           |     |
| 63  | sdj_jetset_bum_bum_REG_02_09_26_re-release                  | JETSET_BUM_BUM_REG                      |     |
| 64  | sdj_jetset_hydrating_62_01_07_26_release                    | JETSET_HYDRATING_62                     |     |

## ⚠️ 仍需注意的小问题

| 项 | 问题 | 处理 |
|---|---|---|
| #19, #20, #50, #51 | 男士香雾的 BO 编号（BO170200/BO171300/BO170700/BO169700）被丢弃 | 用户规则未提，按"barcode 类辅助字段"默认丢弃；如需保留请说 |
| #1, 2, 3, 6, 7, 8, 26, 27, 32–37 | 新名以数字（SKU）开头 | macOS Finder 排序时数字会排在字母前面，影响浏览顺序；如要避免请说"产品名前置" |
| #54 vs #55–57 | `BRAZILIAN_KISS_PRIMARY`（无 SKU）和 3 个带 SKU 的 #55–57 不冲突 ✓ | 但语义上 #54 是"基础版"，建议日后补 SKU 区分 |
| #33 | 原拼写错 `re-relase` 在丢弃列表里能匹配到 | 已处理 ✓ |
| #49 | 原名含空格 `shower oil` | mv 时 source 路径必须用引号包裹 |

## 🚀 等待执行确认

如果以上对照表 OK，回复"开始改名"或"执行"，我用 `mv` 一次性批量改名。
如果有任何条目想调整，告诉我行号 + 想改成什么。
