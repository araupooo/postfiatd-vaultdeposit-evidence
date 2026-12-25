# Claim index — VaultDeposit

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
Paths: transactors `src/xrpld/app/tx/detail/`, protocol `include/xrpl/protocol/`. VaultDeposit.cpp/.h and Transactor.h are transactor-detail files unless pathed.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| ttVAULT_DEPOSIT=68 delegatable mayAuthorizeMPT|mustModifyVault, VaultID+Amount required MPT-supported (A1) | transactions.macro:898-905; tx_format_type68_delegatable | format | verified |
| featureSingleAssetVault off (A1) | transactions.macro:900; Transactor.h:419-420; feature_single_asset_vault_off | temDISABLED | verified |
| Universal-only flags, base mask (A1) | VaultDeposit.h:28-45; Transactor.h:297-299; TxFlags.h:62-63; flags_universal_only_mask | temINVALID_FLAG | verified |
| Universal flag bits pass mask (A1) | TxFlags.h:62-63; flags_universal_ok | tesSUCCESS | verified |
| ltVAULT=0x0084 fields (A2) | ledger_entries.macro:494-511; lt_vault_fields | object | verified |
| Zero VaultID (A3) | VaultDeposit.cpp:40-44; preflight_zero_vault_id | temMALFORMED | verified |
| Zero Amount (A3) | VaultDeposit.cpp:46-47; preflight_zero_amount | temBAD_AMOUNT | verified |
| Negative Amount (A3) | VaultDeposit.cpp:46-47; preflight_negative_amount | temBAD_AMOUNT | verified |
| Zero ID checked before amount (A3) | VaultDeposit.cpp:40-47; preflight_zero_id_before_amount | temMALFORMED | verified |
| Valid preflight (A3) | VaultDeposit.cpp:49; preflight_ok | tesSUCCESS | verified |
| Vault missing (A4) | VaultDeposit.cpp:55-57; preclaim_vault_missing | tecNO_ENTRY | verified |
| Amount asset != vault asset (A4) | VaultDeposit.cpp:60-63; preclaim_wrong_asset | tecWRONG_ASSET | verified |
| canTransfer failure passthrough (A4) | VaultDeposit.cpp:66-72; preclaim_can_transfer_passthrough | tecNO_AUTH | verified |
| Share MPT equals asset, coverage-excluded (A4) | VaultDeposit.cpp:74-83; preclaim_share_equals_asset_internal | tefINTERNAL | verified |
| Share issuance missing (A4) | VaultDeposit.cpp:85-93; preclaim_issuance_missing_internal | tefINTERNAL | verified |
| Share issuance lsfMPTLocked (A4) | VaultDeposit.cpp:95-102; LedgerFormats.h:183; preclaim_issuance_locked_internal | tefINTERNAL | verified |
| Vault asset Issue frozen for depositor (A4) | VaultDeposit.cpp:104-106; preclaim_asset_frozen_issue | tecFROZEN | verified |
| Vault asset MPT frozen/locked (A4) | VaultDeposit.cpp:104-106; preclaim_asset_frozen_mpt | tecLOCKED | verified |
| Vault shares frozen (A4) | VaultDeposit.cpp:108-110; preclaim_shares_frozen | tecLOCKED | verified |
| Private vault owner bypasses domain auth (A4) | VaultDeposit.cpp:112-131; preclaim_private_owner_ok | tesSUCCESS | verified |
| Private non-owner, no DomainID (A4) | VaultDeposit.cpp:112-131; preclaim_private_no_domain_no_auth | tecNO_AUTH | verified |
| Private non-owner valid domain (A4) | VaultDeposit.cpp:118-128; preclaim_private_domain_valid | tesSUCCESS | verified |
| Expired credential suppressed in preclaim (A4) | VaultDeposit.cpp:121-128; preclaim_private_domain_expired_suppressed | tesSUCCESS | verified |
| Invalid domain error passthrough (A4) | VaultDeposit.cpp:123-128; preclaim_private_domain_invalid_passthrough | tecNO_AUTH | verified |
| Public vault no domain check (A4) | VaultDeposit.cpp:112; preclaim_public_no_domain_ok | tesSUCCESS | verified |
| requireAuth source MPT failure (A4) | VaultDeposit.cpp:133-136; preclaim_require_auth_passthrough | tecNO_AUTH | verified |
| accountHolds < amount, frozen/unauth zero (A4) | VaultDeposit.cpp:138-146; preclaim_insufficient_funds | tecINSUFFICIENT_FUNDS | verified |
| Exact funds pass (A4) | VaultDeposit.cpp:138-148; preclaim_exact_funds_ok | tesSUCCESS | verified |
| Wrong asset before frozen (A4) | VaultDeposit.cpp:60-106; preclaim_order_wrong_before_frozen | tecWRONG_ASSET | verified |
| doApply vault missing (A5) | VaultDeposit.cpp:154-156; apply_vault_missing_internal | tefINTERNAL | verified |
| doApply issuance missing (A5) | VaultDeposit.cpp:161-168; apply_issuance_missing_internal | tefINTERNAL | verified |
| Private non-owner enforceMPTokenAuthorization fail (A5) | VaultDeposit.cpp:171-178; apply_private_nonowner_enforce_auth_fail | tecNO_AUTH | verified |
| Private non-owner authorized (A5) | VaultDeposit.cpp:171-178; apply_private_nonowner_enforce_ok | tesSUCCESS | verified |
| Public, no MPToken -> authorizeMPToken (A5) | VaultDeposit.cpp:179-192; apply_public_creates_mptoken | tesSUCCESS | verified |
| authorizeMPToken failure passthrough (A5) | VaultDeposit.cpp:183-192; apply_public_authorize_fail | tecINSUFFICIENT_RESERVE | verified |
| Private owner sets authorized flag via issuer (A5) | VaultDeposit.cpp:194-213; apply_private_owner_authorized_flag | tesSUCCESS | verified |
| assetsToSharesDeposit nullopt (A6) | VaultDeposit.cpp:220-224; apply_shares_none_internal | tecINTERNAL | verified |
| Zero shares created (A6) | VaultDeposit.cpp:226-228; apply_shares_zero_precision_loss | tecPRECISION_LOSS | verified |
| sharesToAssetsDeposit nullopt (A6) | VaultDeposit.cpp:230-233; apply_assets_none_internal | tecINTERNAL | verified |
| Would take more than offered (A6) | VaultDeposit.cpp:234-239; apply_assets_back_exceeds_offered | tecINTERNAL | verified |
| Rounding leaves remainder undeposited (A6) | VaultDeposit.cpp:230-241; apply_assets_back_less_ok | tesSUCCESS | verified |
| Number overflow_error (A6) | VaultDeposit.cpp:243-254; apply_overflow_path_dry | tecPATH_DRY | verified |
| AssetsTotal over nonzero maximum (A6) | VaultDeposit.cpp:260-267; apply_limit_exceeded | tecLIMIT_EXCEEDED | verified |
| Maximum zero = no limit (A6) | VaultDeposit.cpp:265-267; apply_limit_zero_unlimited | tesSUCCESS | verified |
| Total exactly maximum ok (A6) | VaultDeposit.cpp:265-267; apply_limit_exact_ok | tesSUCCESS | verified |
| Depositor->vault accountSend fail, fee waived (A6) | VaultDeposit.cpp:269-278; apply_asset_send_fail_passthrough | tecINSUFFICIENT_FUNDS | verified |
| Post-send negative balance sanity (A6) | VaultDeposit.cpp:280-292; apply_negative_balance_internal | tefINTERNAL | verified |
| Vault->depositor share send fail (A6) | VaultDeposit.cpp:294-304; apply_share_send_fail_passthrough | tecLOCKED | verified |
| Success: totals/available += deposited, associateAsset (A6) | VaultDeposit.cpp:260-261,306-308; apply_success_totals | tesSUCCESS | verified |
