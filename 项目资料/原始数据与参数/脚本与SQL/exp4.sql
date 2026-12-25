DROP TABLE IF EXISTS staging_weblogs;

CREATE EXTERNAL TABLE staging_weblogs (
  remote_addr STRING,
  remote_user STRING,
  time_local STRING,
  request STRING,
  status STRING,
  body_bytes_sent STRING,
  http_referer STRING,
  http_user_agent STRING,
  valid STRING,
  time_local_date STRING,
  time_local_date_hour STRING,
  http_referer_domain STRING
)
ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
STORED AS TEXTFILE
LOCATION '/cleanweblogs/2026_12';

DROP DATABASE IF EXISTS logdb_WeblogTeam16 CASCADE;
CREATE DATABASE logdb_WeblogTeam16;
USE logdb_WeblogTeam16;

CREATE EXTERNAL TABLE logs_WeblogTeam16 (
  ip STRING,
  time_local STRING,
  time_local_date STRING,
  time_local_date_hour STRING,
  url STRING,
  quantity STRING,
  referer STRING,
  referer_domain STRING,
  user_agent STRING,
  status STRING
)
PARTITIONED BY (logdate STRING)
ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
STORED AS TEXTFILE
LOCATION '/hive_data/logdb_weblogteam16/logs_weblogteam16';

ALTER TABLE logs_WeblogTeam16 ADD IF NOT EXISTS PARTITION (logdate='2026-11')
LOCATION '/hive_data/logdb_weblogteam16/logs_weblogteam16/logdate=2026-11';

INSERT OVERWRITE TABLE logs_WeblogTeam16 PARTITION (logdate='2026-11')
SELECT remote_addr, time_local, substr(time_local_date, 1, 10),
       time_local_date_hour, request, body_bytes_sent, http_referer,
       http_referer_domain, http_user_agent, status
FROM default.staging_weblogs
WHERE valid = 'true';

SELECT COUNT(*) AS total_rows FROM logs_WeblogTeam16;
