source env.sh
for ((i=0;i<600;i++));do
 if test -f screen.json;then
    if bash package.sh;then exit 0;fi
    touch PACKAGE.failed
    exit 1
 fi
 sleep 1
done
exit 1
