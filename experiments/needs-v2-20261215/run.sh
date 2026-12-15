set -euo pipefail
umask 077
test "$SLURM_JOB_ID" = 214928
export PYTHONPATH="$PWD/ledgercredit:$PWD/tests" TMPDIR="$PWD" PYTHONDONTWRITEBYTECODE=1
py=/file_storage01/home/weiyu/lanyi/envs/successful_phase05_20261007/bin/python
sha256sum -c SHA256SUMS_NEEDS_V2
if ! test -s needs.patch; then "$py" -B prepare.py; fi
"$py" -B -m unittest discover -s tests >TESTS.log 2>&1 || { tail -40 TESTS.log; exit 1; }
tail -4 TESTS.log
unset PYTHONPATH
test ! -d RAW
exec bash ledgercredit/service.sh "$PWD" mtp needs
