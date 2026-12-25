#!/usr/bin/env bash
# Fetch postfiatd at the pinned commit, verify HEAD, grep anchors.
set -euo pipefail
PIN=0085a1ff885d6a446369cf73a4430f75af22be55
WORK="$(mktemp -d)"
git init -q "$WORK"; cd "$WORK"
git remote add origin https://github.com/postfiatorg/postfiatd.git
git fetch -q --depth 1 origin "$PIN"
git checkout -q FETCH_HEAD
HEAD_SHA="$(git rev-parse HEAD)"; echo "$HEAD_SHA"
test "$HEAD_SHA" = "$PIN"
echo "PIN VERIFIED: HEAD == $PIN"
grep -n "VaultDeposit::preflight" src/xrpld/app/tx/detail/VaultDeposit.cpp
grep -n "VaultDeposit::preclaim" src/xrpld/app/tx/detail/VaultDeposit.cpp
grep -n "VaultDeposit::doApply" src/xrpld/app/tx/detail/VaultDeposit.cpp
grep -n "TRANSACTION(ttVAULT_DEPOSIT, 68, VaultDeposit," include/xrpl/protocol/detail/transactions.macro
grep -n "LEDGER_ENTRY(ltVAULT, 0x0084, Vault, vault," include/xrpl/protocol/detail/ledger_entries.macro
grep -n "tecPRECISION_LOSS = 197" include/xrpl/protocol/TER.h
grep -n "tecLIMIT_EXCEEDED = 195" include/xrpl/protocol/TER.h
echo "UPSTREAM PIN CHECK PASS"
