set -euo pipefail
umask 077
test "$SLURM_JOB_ID" = 214928
export PYTHONPATH="$PWD:$PWD/ledgercredit:$PWD/tests" TMPDIR="$PWD" PYTHONDONTWRITEBYTECODE=1
py=/file_storage01/home/weiyu/lanyi/envs/successful_phase05_20261007/bin/python
sha256sum -c SHA256SUMS_NEEDS_V4
"$py" -B prepare.py
"$py" -B -m unittest discover -s tests >ALL_TESTS.log 2>&1 || { tail -40 ALL_TESTS.log; exit 1; }
tail -4 ALL_TESTS.log
unset PYTHONPATH
test ! -d RAW
exec bash ledgercredit/service.sh "$PWD" mtp needs
