set -euo pipefail
for test in test_A test_bridge test_B test_merge test_report test_verify test_layout; do
  "$V/bin/python" -B CODE/$test.py
done
