DROP DATABASE IF EXISTS logdb_WeblogTeam16;
CREATE DATABASE logdb_WeblogTeam16 DEFAULT CHARACTER SET utf8mb4;
USE logdb_WeblogTeam16;

CREATE TABLE log_pv_2026_11 (
  time_local_date CHAR(10),
  quantity BIGINT
);

CREATE TABLE log_ip_2026_11 (
  time_local_date CHAR(10),
  quantity BIGINT
);

CREATE TABLE log_ip_br_2026_11 (
  time_local_date CHAR(10),
  bounceRate DOUBLE
);

CREATE TABLE log_newip_2026_11 (
  time_local_date CHAR(10),
  quantity BIGINT
);

CREATE TABLE log_time_2026_11 (
  time_local_date CHAR(10),
  time_local_date_hour CHAR(2),
  quantity BIGINT
);

CREATE TABLE log_source_2026_11 (
  time_local_date CHAR(10),
  referer_domain VARCHAR(255),
  quantity BIGINT
);

CREATE TABLE log_browser_2026_11 (
  time_local_date CHAR(10),
  user_agent VARCHAR(1000),
  quantity BIGINT
);

SHOW TABLES;
DESC log_pv_2026_11;
DESC log_time_2026_11;
