USE logdb_WeblogTeam16;

DROP VIEW IF EXISTS br_tab;
DROP VIEW IF EXISTS br_ip_tab;
DROP VIEW IF EXISTS all_ip_tab;
DROP VIEW IF EXISTS ips;
DROP TABLE IF EXISTS log_pv_2026_11;
DROP TABLE IF EXISTS log_ip_2026_11;
DROP TABLE IF EXISTS log_ip_br_2026_11;
DROP TABLE IF EXISTS log_newip_2026_11;
DROP TABLE IF EXISTS log_time_2026_11;
DROP TABLE IF EXISTS log_source_2026_11;
DROP TABLE IF EXISTS log_browser_2026_11;

-- 1. 页面浏览量 PV 统计：按请求日期分组
CREATE TABLE log_pv_2026_11 AS
SELECT time_local_date, COUNT(*) AS quantity
FROM logs_WeblogTeam16
GROUP BY time_local_date;

-- 2. 独立 IP 数 UIP 统计：按请求日期分组
CREATE TABLE log_ip_2026_11 AS
SELECT time_local_date, COUNT(DISTINCT ip) AS quantity
FROM logs_WeblogTeam16
GROUP BY time_local_date;

-- 3. 跳出率 BR 统计
CREATE VIEW br_tab AS
SELECT time_local_date, ip
FROM logs_WeblogTeam16
GROUP BY time_local_date, ip
HAVING COUNT(*) = 1;

CREATE VIEW br_ip_tab AS
SELECT time_local_date, COUNT(*) AS br_count
FROM br_tab
GROUP BY time_local_date;

CREATE VIEW all_ip_tab AS
SELECT time_local_date, COUNT(*) AS vv_count
FROM logs_WeblogTeam16
GROUP BY time_local_date;

CREATE TABLE log_ip_br_2026_11 AS
SELECT a.time_local_date,
       ROUND(b.br_count / a.vv_count, 4) AS bounceRate
FROM all_ip_tab a
JOIN br_ip_tab b ON a.time_local_date = b.time_local_date;

-- 4. 新增 IP 数 NIP 统计
CREATE VIEW ips AS
SELECT time_local_date, ip,
       ROW_NUMBER() OVER (PARTITION BY ip ORDER BY time_local_date ASC) AS flag
FROM (SELECT DISTINCT time_local_date, ip FROM logs_WeblogTeam16) t;

CREATE TABLE log_newip_2026_11 AS
SELECT time_local_date, COUNT(*) AS quantity
FROM ips
WHERE flag = 1
GROUP BY time_local_date;

-- 5. 用户每小时 PV 统计：提取 yyyyMMddHH 中的小时部分
CREATE TABLE log_time_2026_11 AS
SELECT time_local_date,
       substr(time_local_date_hour, 9, 2) AS time_local_date_hour,
       COUNT(*) AS quantity
FROM logs_WeblogTeam16
GROUP BY time_local_date, substr(time_local_date_hour, 9, 2);

-- 6. 用户来源域名统计
CREATE TABLE log_source_2026_11 AS
SELECT time_local_date, referer_domain, COUNT(*) AS quantity
FROM logs_WeblogTeam16
GROUP BY time_local_date, referer_domain;

-- 7. 用户访问设备（浏览器）统计
CREATE TABLE log_browser_2026_11 AS
SELECT time_local_date, user_agent, COUNT(*) AS quantity
FROM logs_WeblogTeam16
GROUP BY time_local_date, user_agent;

SHOW TABLES;
