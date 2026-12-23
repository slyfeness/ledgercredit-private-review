source env.sh
for ((i=0;i<600;i++));do
 if test -f SCREEN.ok;then exec bash run_replay.sh;fi
 if test -f PACKAGE.failed;then exit 1;fi
 sleep 1
done
echo "Timed out waiting for verified train and val Parquet" >&2
exit 1
