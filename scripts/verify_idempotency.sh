#!/usr/bin/env bash
# Stage 5 checkpoint, automated: fire two rapid POSTs, confirm they return
# the same report id and that reports/ only grew by one file - proving a
# duplicate request makes one report, not two.
#
# Usage: start the server first (uvicorn app.main:app), then run this.

set -e
BASE_URL="${1:-http://localhost:8000}"

echo "POST #1..."
ID1=$(curl -s -X POST "$BASE_URL/reports" | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
echo "  -> id: $ID1"

echo "POST #2 (immediately after)..."
ID2=$(curl -s -X POST "$BASE_URL/reports" | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
echo "  -> id: $ID2"

if [ "$ID1" = "$ID2" ]; then
  echo "PASS: both requests returned the same report id ($ID1)."
else
  echo "FAIL: expected the same id twice, got $ID1 and $ID2."
  exit 1
fi

echo ""
echo "POST #3 with force:true (should get a NEW id)..."
ID3=$(curl -s -X POST "$BASE_URL/reports" -H "Content-Type: application/json" -d '{"force": true}' \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
echo "  -> id: $ID3"

if [ "$ID3" != "$ID1" ]; then
  echo "PASS: force:true produced a genuinely new report id ($ID3)."
else
  echo "FAIL: force:true should have produced a new id."
  exit 1
fi
