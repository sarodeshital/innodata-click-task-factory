#!/usr/bin/env bash
set -u

cd /workspace

mkdir -p /logs/verifier

cp /tests/test_feature.py /workspace/tests/test_feature.py

pytest tests/test_formatting.py -q
REG_RC=$?

if [ $REG_RC -ne 0 ]; then
    echo "0.0" > /logs/verifier/reward.txt
    exit 0
fi

pytest tests/test_feature.py -q
FEAT_RC=$?

if [ $FEAT_RC -eq 0 ]; then
    echo "1.0" > /logs/verifier/reward.txt
else
    echo "0.0" > /logs/verifier/reward.txt
fi

exit 0
