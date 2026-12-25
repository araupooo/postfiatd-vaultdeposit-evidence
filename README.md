# Postfiatd VaultDeposit evidence pack

VaultDeposit transactor rules at a pinned commit: transaction
format (type 68, delegatable, featureSingleAssetVault),
universal-only flags, ltVAULT object, preflight zero-ID and
amount checks, preclaim vault/asset/transferability, frozen
asset and shares, private-vault domain authorization,
requireAuth and funds, apply MPToken authorization, exchange
conversion with precision-loss and overflow handling, asset
maximum limit, fee-waived asset/share transfers, and result
codes.
Evidence: `evidence/2026-12-25-vaultdeposit/` (REPORT.md,
INDEX.md, harness/model.py, scripts/verify-upstream-pin.sh,
unedited logs, MANIFEST.sha256, clean-clone transcript
archived in repo; the clean-clone check also runs in CI).
CI: harness, upstream pin, manifest, tamper detection, clean
clone; separate tamper-abort expected-failure workflow.
`ci-evidence.md` at the repository root archives the
verification evidence for this pack: harness result and
digest, manifest and tamper checks, and clean-clone evidence.
