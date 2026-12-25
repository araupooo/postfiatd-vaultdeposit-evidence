# Postfiatd VaultDeposit evidence pack

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. [FAKTA] Every source claim below
was read at that commit in a local checkout and cited by
file and line. [ANALISIS] The harness is a synthetic branch
model of those citations; it does not execute postfiatd or
observe a ledger. Helper outcomes (canTransfer, validDomain,
requireAuth, exchange conversion, accountSend) are model
inputs, not re-derived. [ESTIMASI] No live quantities estimated.

Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. VaultDeposit.cpp/.h and
Transactor.h are transactor-detail files unless pathed.

## A1. Format, flags, feature gate

[FAKTA] `ttVAULT_DEPOSIT` is type 68, delegatable, gated on
`featureSingleAssetVault`, consequences
`mayAuthorizeMPT | mustModifyVault`, fields `sfVaultID`
required and `sfAmount` required with `soeMPTSupported`
(`detail/transactions.macro:898-905`). The class derives
from `Transactor`, `Normal` consequences, declares only
preflight/preclaim/doApply (`VaultDeposit.h:28-45`), so the
base flags mask applies: base returns `tfUniversalMask`
(`Transactor.h:297-299`), `tfUniversal`/`tfUniversalMask`
at `TxFlags.h:62-63` — universal-only flags.

## A2. Ledger object

[FAKTA] `ltVAULT` is 0x0084 with required PreviousTxnID/LgrSeq,
Sequence, OwnerNode, Owner, Account, Asset, ShareMPTID,
WithdrawalPolicy; optional Data; default AssetsTotal,
AssetsAvailable, AssetsMaximum, LossUnrealized, Scale; no
SharesTotal (MPTIssuance outstanding) and no domain ID on the
vault itself (`detail/ledger_entries.macro:494-511`).

## A3. Preflight

[FAKTA] Zero `sfVaultID` returns `temMALFORMED`
(`VaultDeposit.cpp:40-44`), checked before amount;
`sfAmount <= 0` returns `temBAD_AMOUNT` (cpp:46-47);
otherwise `tesSUCCESS` (cpp:49). No asset, account, or
existence check happens in preflight [ANALISIS: those are
preclaim, A4].

## A4. Preclaim, in source order

[FAKTA] Missing vault `tecNO_ENTRY` (cpp:55-57); amount
asset differing from vault `sfAsset` `tecWRONG_ASSET`
(cpp:60-63); `canTransfer` depositor-to-vault-account
failure passthrough (cpp:66-72). Coverage-excluded internal
guards: share MPT equal to asset, missing share issuance,
or issuance `lsfMPTLocked` (0x1, `LedgerFormats.h:183`) each
`tefINTERNAL` (cpp:74-102). Asset frozen for depositor:
`tecFROZEN` for an Issue, `tecLOCKED` for an MPT
(cpp:104-106); shares frozen `tecLOCKED` (cpp:108-110).
Private vault (`lsfVaultPrivate`, cpp:112) non-owner:
DomainID from share issuance; absent domain `tecNO_AUTH`,
`validDomain` error passthrough except `tecEXPIRED`
suppressed so doApply can delete expired credentials
(cpp:112-131). Owner and public vaults skip this.
Then `requireAuth` on the asset passthrough (cpp:133-136)
and `accountHolds` (frozen/unauthorized counted zero, full
balance) below amount `tecINSUFFICIENT_FUNDS`
(cpp:138-146); else `tesSUCCESS` (cpp:148).

## A5. Apply: share-holding authorization

[FAKTA] Missing vault or share issuance in doApply is
`tefINTERNAL` (cpp:154-168). Private non-owner must pass
`enforceMPTokenAuthorization`, error passthrough
(cpp:171-178). Otherwise an MPToken for the depositor is
created via `authorizeMPToken` if absent, error passthrough
(cpp:179-192); a private-vault owner additionally gets the
authorized flag set through the issuer pseudo-account call
(cpp:194-213). [ANALISIS] Authorization side effects precede
exchange computation, so a later tec failure in the same
apply is the only thing standing between them and commit;
sandbox/rollback semantics are Transactor-level, not modelled.

## A6. Apply: exchange, limit, transfers

[FAKTA] Exchange is computed before any transfer:
`assetsToSharesDeposit` nullopt `tecINTERNAL` (cpp:220-224),
zero shares `tecPRECISION_LOSS` (cpp:226-228),
`sharesToAssetsDeposit` nullopt or assets-back above the
offered amount `tecINTERNAL` (cpp:230-239), so rounding can
deposit less than offered but never more [ANALISIS].
`std::overflow_error` from Number becomes `tecPATH_DRY`
(cpp:243-254). `sfAssetsTotal` and `sfAssetsAvailable` both
increase by assets deposited and the vault is updated
(cpp:260-261) before the limit check: nonzero
`sfAssetsMaximum` exceeded by new total gives
`tecLIMIT_EXCEEDED` (cpp:265-267); maximum zero is unlimited.
Assets move depositor-to-vault then shares vault-to-depositor,
both `accountSend` with transfer fee waived, errors
passthrough (cpp:269-278, 294-304), with a negative-balance
sanity check `tefINTERNAL` between them (cpp:280-292).
`associateAsset` then `tesSUCCESS` (cpp:306-308).

## A7. Result codes and limits

[FAKTA] Codes used: temMALFORMED -299 / temBAD_AMOUNT
(`TER.h:87-89`), tecPATH_DRY 128, tecNO_AUTH 134,
tecFROZEN 137, tecNO_ENTRY 140, tecINTERNAL 144,
tecINSUFFICIENT_FUNDS 159, tecLOCKED 192, tecWRONG_ASSET
194, tecLIMIT_EXCEEDED 195, tecPRECISION_LOSS 197
(`TER.h:294,300,303,306,310,325,358,360,361,363`).
[ANALISIS] Unproven here: exchange-rate formula internals
(View.h helpers), credential/domain internals, reserve
charging for a newly created MPToken, and invariant checks.
Harness: 49/49 synthetic cases, digest `b7745767cf46480c8adc6619177352bc3b2b6203525e8ff732203bd742845c4e`.
