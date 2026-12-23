#!/bin/bash
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
tail -5 control.log
if test -f ACTIVE;then
 active=$(cat ACTIVE)
 for f in "$active"/INIT.json "$active"/STARTED.json PROGRESS.json;do
  if test -f "$f";then cat "$f";fi
 done
 if test -s "$active/STEP";then
  sacct -j "$(cat "$active/STEP")" -n -o JobID,State,Elapsed,ExitCode
 fi
fi
