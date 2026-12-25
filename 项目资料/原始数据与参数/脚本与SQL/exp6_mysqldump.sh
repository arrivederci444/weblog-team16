#!/bin/bash
echo "=== mysqldump ==="
mysqldump -uhive -phive logdb_WeblogTeam16 > /home/hadoop/test16.sql 2>/home/hadoop/mysqldump_err.log
echo "dump rc=$?"
ls -l /home/hadoop/test16.sql
head -n 25 /home/hadoop/test16.sql
echo "..."
grep -c "INSERT INTO" /home/hadoop/test16.sql
echo "=== GUI test ==="
export DISPLAY=:0
xdotool getdisplaygeometry 2>&1
echo "xauth: $XAUTHORITY"
ls -la /home/hadoop/.Xauthority 2>&1
XDG_RUNTIME_DIR=/run/user/$(id -u) scrot /home/hadoop/gui_test.png 2>&1
ls -l /home/hadoop/gui_test.png 2>&1
