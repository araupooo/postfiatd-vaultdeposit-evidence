#!/usr/bin/env python3
"""Synthetic offline model of VaultDeposit branches at pinned postfiatd
0085a1ff885d6a446369cf73a4430f75af22be55. Does not execute postfiatd and does not observe a ledger.
Helper results (canTransfer, validDomain, exchange math) are inputs."""
import hashlib, json, sys
PIN="0085a1ff885d6a446369cf73a4430f75af22be55"
TX_TYPE=68  # transactions.macro:898-905
LT_VAULT=0x0084  # ledger_entries.macro:494-511
VAULT_FIELDS=("sfOwner","sfAccount","sfAsset","sfAssetsTotal","sfAssetsAvailable","sfAssetsMaximum","sfShareMPTID","sfWithdrawalPolicy","sfScale")
TF_UNIVERSAL=0xC0000000  # TxFlags.h:62 (fully-canonical|inner-batch bits modelled)
def preflight(feature=True,flags=0,vault_zero=False,amount=100):
    if not feature: return "temDISABLED"
    if flags & ~TF_UNIVERSAL: return "temINVALID_FLAG"
    if vault_zero: return "temMALFORMED"  # cpp:40-44
    if amount<=0: return "temBAD_AMOUNT"  # cpp:46-47
    return "tesSUCCESS"
def preclaim(vault=True,wrong_asset=False,can_transfer="tesSUCCESS",share_eq_asset=False,issuance=True,issuance_locked=False,asset_frozen=False,asset_is_issue=True,shares_frozen=False,private=False,is_owner=False,domain="valid",require_auth="tesSUCCESS",holds=1000,amount=100):
    if not vault: return "tecNO_ENTRY"  # cpp:55-57
    if wrong_asset: return "tecWRONG_ASSET"  # cpp:60-63
    if can_transfer!="tesSUCCESS": return can_transfer  # cpp:66-72
    if share_eq_asset: return "tefINTERNAL"  # cpp:74-83
    if not issuance: return "tefINTERNAL"  # cpp:85-93
    if issuance_locked: return "tefINTERNAL"  # cpp:95-102
    if asset_frozen: return "tecFROZEN" if asset_is_issue else "tecLOCKED"  # cpp:104-106
    if shares_frozen: return "tecLOCKED"  # cpp:108-110
    if private and not is_owner:  # cpp:112-131
        if domain is None: return "tecNO_AUTH"
        if domain not in ("valid","tecEXPIRED"): return domain
    if require_auth!="tesSUCCESS": return require_auth  # cpp:133-136
    if holds<amount: return "tecINSUFFICIENT_FUNDS"  # cpp:138-146
    return "tesSUCCESS"
def do_apply(vault=True,issuance=True,private=False,is_owner=False,enforce="tesSUCCESS",mptoken=True,authorize="tesSUCCESS",shares=50,assets_back=100,amount=100,overflow=False,total=0,maximum=0,asset_send="tesSUCCESS",neg_balance=False,share_send="tesSUCCESS"):
    if not vault: return "tefINTERNAL"  # cpp:154-156
    if not issuance: return "tefINTERNAL"  # cpp:161-168
    if private and not is_owner:
        if enforce!="tesSUCCESS": return enforce  # cpp:171-178
    elif not mptoken and authorize!="tesSUCCESS":
        return authorize  # cpp:179-192 (owner-flag call cpp:194-213 modelled same)
    if overflow: return "tecPATH_DRY"  # cpp:243-254
    if shares is None: return "tecINTERNAL"  # cpp:220-224
    if shares==0: return "tecPRECISION_LOSS"  # cpp:226-228
    if assets_back is None or assets_back>amount: return "tecINTERNAL"  # cpp:230-239
    if maximum!=0 and total+assets_back>maximum: return "tecLIMIT_EXCEEDED"  # cpp:260-267
    if asset_send!="tesSUCCESS": return asset_send  # cpp:269-278
    if neg_balance: return "tefINTERNAL"  # cpp:280-292
    if share_send!="tesSUCCESS": return share_send  # cpp:294-304
    return "tesSUCCESS"  # cpp:306-308
CASES=[
    ('tx_format_type68_delegatable', 'format', lambda: 'format' if TX_TYPE==68 else 'bad'),
    ('feature_single_asset_vault_off', 'temDISABLED', lambda: preflight(feature=False)),
    ('flags_universal_only_mask', 'temINVALID_FLAG', lambda: preflight(flags=0x00010000)),
    ('flags_universal_ok', 'tesSUCCESS', lambda: preflight(flags=TF_UNIVERSAL)),
    ('lt_vault_fields', 'object', lambda: 'object' if LT_VAULT==0x0084 and 'sfShareMPTID' in VAULT_FIELDS else 'bad'),
    ('preflight_zero_vault_id', 'temMALFORMED', lambda: preflight(vault_zero=True)),
    ('preflight_zero_amount', 'temBAD_AMOUNT', lambda: preflight(amount=0)),
    ('preflight_negative_amount', 'temBAD_AMOUNT', lambda: preflight(amount=-5)),
    ('preflight_zero_id_before_amount', 'temMALFORMED', lambda: preflight(vault_zero=True,amount=0)),
    ('preflight_ok', 'tesSUCCESS', lambda: preflight()),
    ('preclaim_vault_missing', 'tecNO_ENTRY', lambda: preclaim(vault=False)),
    ('preclaim_wrong_asset', 'tecWRONG_ASSET', lambda: preclaim(wrong_asset=True)),
    ('preclaim_can_transfer_passthrough', 'tecNO_AUTH', lambda: preclaim(can_transfer='tecNO_AUTH')),
    ('preclaim_share_equals_asset_internal', 'tefINTERNAL', lambda: preclaim(share_eq_asset=True)),
    ('preclaim_issuance_missing_internal', 'tefINTERNAL', lambda: preclaim(issuance=False)),
    ('preclaim_issuance_locked_internal', 'tefINTERNAL', lambda: preclaim(issuance_locked=True)),
    ('preclaim_asset_frozen_issue', 'tecFROZEN', lambda: preclaim(asset_frozen=True,asset_is_issue=True)),
    ('preclaim_asset_frozen_mpt', 'tecLOCKED', lambda: preclaim(asset_frozen=True,asset_is_issue=False)),
    ('preclaim_shares_frozen', 'tecLOCKED', lambda: preclaim(shares_frozen=True)),
    ('preclaim_private_owner_ok', 'tesSUCCESS', lambda: preclaim(private=True,is_owner=True)),
    ('preclaim_private_no_domain_no_auth', 'tecNO_AUTH', lambda: preclaim(private=True,domain=None)),
    ('preclaim_private_domain_valid', 'tesSUCCESS', lambda: preclaim(private=True,domain='valid')),
    ('preclaim_private_domain_expired_suppressed', 'tesSUCCESS', lambda: preclaim(private=True,domain='tecEXPIRED')),
    ('preclaim_private_domain_invalid_passthrough', 'tecNO_AUTH', lambda: preclaim(private=True,domain='tecNO_AUTH')),
    ('preclaim_public_no_domain_ok', 'tesSUCCESS', lambda: preclaim(private=False,domain=None)),
    ('preclaim_require_auth_passthrough', 'tecNO_AUTH', lambda: preclaim(require_auth='tecNO_AUTH')),
    ('preclaim_insufficient_funds', 'tecINSUFFICIENT_FUNDS', lambda: preclaim(holds=50,amount=100)),
    ('preclaim_exact_funds_ok', 'tesSUCCESS', lambda: preclaim(holds=100,amount=100)),
    ('preclaim_order_wrong_before_frozen', 'tecWRONG_ASSET', lambda: preclaim(wrong_asset=True,asset_frozen=True)),
    ('apply_vault_missing_internal', 'tefINTERNAL', lambda: do_apply(vault=False)),
    ('apply_issuance_missing_internal', 'tefINTERNAL', lambda: do_apply(issuance=False)),
    ('apply_private_nonowner_enforce_auth_fail', 'tecNO_AUTH', lambda: do_apply(private=True,enforce='tecNO_AUTH')),
    ('apply_private_nonowner_enforce_ok', 'tesSUCCESS', lambda: do_apply(private=True)),
    ('apply_public_creates_mptoken', 'tesSUCCESS', lambda: do_apply(mptoken=False)),
    ('apply_public_authorize_fail', 'tecINSUFFICIENT_RESERVE', lambda: do_apply(mptoken=False,authorize='tecINSUFFICIENT_RESERVE')),
    ('apply_private_owner_authorized_flag', 'tesSUCCESS', lambda: do_apply(private=True,is_owner=True)),
    ('apply_shares_none_internal', 'tecINTERNAL', lambda: do_apply(shares=None)),
    ('apply_shares_zero_precision_loss', 'tecPRECISION_LOSS', lambda: do_apply(shares=0)),
    ('apply_assets_none_internal', 'tecINTERNAL', lambda: do_apply(assets_back=None)),
    ('apply_assets_back_exceeds_offered', 'tecINTERNAL', lambda: do_apply(amount=100,assets_back=101)),
    ('apply_assets_back_less_ok', 'tesSUCCESS', lambda: do_apply(amount=100,assets_back=99)),
    ('apply_overflow_path_dry', 'tecPATH_DRY', lambda: do_apply(overflow=True)),
    ('apply_limit_exceeded', 'tecLIMIT_EXCEEDED', lambda: do_apply(total=950,maximum=1000,amount=100,assets_back=100)),
    ('apply_limit_zero_unlimited', 'tesSUCCESS', lambda: do_apply(total=10**9,maximum=0)),
    ('apply_limit_exact_ok', 'tesSUCCESS', lambda: do_apply(total=900,maximum=1000,amount=100,assets_back=100)),
    ('apply_asset_send_fail_passthrough', 'tecINSUFFICIENT_FUNDS', lambda: do_apply(asset_send='tecINSUFFICIENT_FUNDS')),
    ('apply_negative_balance_internal', 'tefINTERNAL', lambda: do_apply(neg_balance=True)),
    ('apply_share_send_fail_passthrough', 'tecLOCKED', lambda: do_apply(share_send='tecLOCKED')),
    ('apply_success_totals', 'tesSUCCESS', lambda: do_apply()),
]
def main():
    cases=[]
    for name,expected,fn in CASES:
        actual=fn(); ok=(actual==expected)
        cases.append({"case":name,"expected":expected,"actual":actual,"detail":"ok" if ok else "MISMATCH","pass":ok})
    passed=sum(c["pass"] for c in cases)
    digest=hashlib.sha256(json.dumps(cases,sort_keys=True).encode()).hexdigest()
    out={"pin":PIN,"cases":cases,"passed":passed,"total":len(cases),"overall_pass":passed==len(cases),"digest":digest}
    print(json.dumps(out,indent=2,sort_keys=True))
    print(f"HARNESS {'PASS' if out['overall_pass'] else 'FAIL'}: {passed}/{len(cases)} cases passed",file=sys.stderr)
    print(f"digest: {digest}",file=sys.stderr)
    return 0 if out["overall_pass"] else 1
if __name__=="__main__":
    raise SystemExit(main())
