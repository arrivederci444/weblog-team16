#!/bin/bash
CONNECT='jdbc:mysql://localhost:3306/logdb_WeblogTeam16?useSSL=false&allowPublicKeyRetrieval=true&serverTimezone=UTC&characterEncoding=utf8'
for t in log_ip_2026_11 log_ip_br_2026_11 log_newip_2026_11 log_time_2026_11 log_source_2026_11 log_browser_2026_11; do
  echo "=== exporting $t ==="
  /opt/sqoop-1.4.6/bin/sqoop export \
    --connect "$CONNECT" \
    --username hive --password hive \
    --table "$t" \
    --export-dir "/user/hive/warehouse/logdb_weblogteam16.db/$t" \
    --input-fields-terminated-by '\001' \
    -m 1 > "/home/hadoop/sqoop_$t.log" 2>&1
  echo "$t RC=$?"
  tail -n 2 "/home/hadoop/sqoop_$t.log"
done
