# 网约车实时数据仓库 (Ride-Hailing Realtime Lakehouse)

## 项目简介
本项目基于 **MySQL + Flink CDC + Apache Paimon + HDFS + Apache Doris** 构建流批一体的网约车实时湖仓架构，覆盖 **ODS → DWD/DIM → DWS** 三层模型，实时汇聚 8 张核心业务表并构建 **27 个字段的订单大宽表**写入 Doris，为运营实时监控看板与上层大模型智能问数（Text2SQL）提供秒级延迟、口径一致的数据底座。

## 实时湖仓架构

```mermaid
flowchart LR
    MYSQL[(MySQL 业务库 8 表)] -->|Flink CDC Binlog| ODS[Paimon ODS 贴源层]
    ODS -->|去空格/空值标准化| DWD[Paimon DWD 事实明细 & DIM 维度层]
    DWD -->|Flink 流表 Left Join + Lookup Join 维表| DWS[Doris DWS 27字段订单宽表]
    DWS --> BI[实时运营指标: 全平台/分城市冒发率]
    DWS --> AI[大模型 Text2SQL 智能问数底座]
```

## 业务表覆盖与分层说明
- **ODS 层（`sql/01_ods/`）**：通过 `mysql-cdc` 实时采集 8 张业务表（`order`、`passenger`、`driver`、`review`、`complaint`、`activity`、`prize`、`record`），全量快照 + Binlog 增量无缝切换写入 HDFS 上的 Paimon 湖表。
- **DIM 层（`sql/02_dim/`）** & **DWD 层（`sql/03_dwd/`）**：执行字符串 `TRIM` 去首尾空格、空字符串 `NULLIF(..., '')` 标准化等清洗逻辑，保持主键、金额与时间原值。
- **DWS 层（`sql/04_dws/dws_order_wide.sql`）**：
  - 使用 `FOR SYSTEM_TIME AS OF proctime` **Lookup Join** 关联 `dim_passenger`、`dim_driver`、`dim_activity`、`dim_prize` 四张维表，避免全量维表长期驻留 Flink State 导致内存膨胀；
  - 配置 `execution.checkpointing.interval = 10 s` 保障端到端一致性，设置 `table.exec.state.ttl = 86400000`（1 天）防止双流 Join 历史订单状态无限膨胀导致 OOM；
  - 输出至 Doris `dws.dws_order_wide`（`DISTRIBUTED BY HASH(order_id) BUCKETS 10`，生产环境建议采用 `UNIQUE KEY(order_id)` Merge-On-Write 防止状态更新产生重复计数）。
- **运营指标层（`sql/05_metrics/operation_metrics.sql`）**：输出全平台总冒发率、每小时/每天冒发率及分城市每日冒发率（`status >= 1` 占比）。

## 快速验证（本地模拟与合规检查）
```bash
python scripts/generate_mock_data.py
python -m unittest discover -s tests -v
```

> 集群提交时，请将 SQL 中的 `<YOUR_MYSQL_HOST>`、`<YOUR_MYSQL_PASSWORD>`、`<YOUR_DORIS_FENODES>`、`<YOUR_DORIS_PASSWORD>` 替换为实际集群配置。
