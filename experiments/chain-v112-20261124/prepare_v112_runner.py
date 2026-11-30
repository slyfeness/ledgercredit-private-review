from pathlib import Path

previous = Path(r"C:/Users/24413/.codex/chain-v111-20261124")
runner = (previous/"v111_runner.py").read_text(encoding="utf-8")
runner = runner.replace("v111_normalize","v112_normalize").replace("prompt_v111_","prompt_v112_")
runner = runner.replace("ledger_v111.py","ledger_v112.py").replace("# v11.1 小批量运行记录","# v11.2 小批量运行记录")
for old,new in {
"4bef13bf491f8c3e8a9c52e8475211da29bf004f98f4505056b87ef1795216fb":"2a99a5a53d4c066889afe4354151afc2736df578e8772cd0852002bdaec05991",
"b1f05f5482bda64f99ab0e0416e67979abd039275e33259b2b1c3145bf2b80dd":"18c110ff7ce29ea82d179e8c5da0392357600639060480fbd0b99040dd758293",
"328062da20021973867dd0fbe0779c7d61cbb1df620387f90b2b5d05cbcbe190":"57164fa6fef7f084e5528f0e31c128d5db99b8f91eb02276bbfd18a5350111fc",
"6eee336b3be4b24284e23cff2a25a82febfe640e5e740e6d101b485629bf0e7e":"64ddfe7252fbb0b46983408695e51d5ae04a306fff40edda18216bba8e6d44d8",
}.items():
    assert old in runner
    runner = runner.replace(old,new)
Path("v112_runner.py").write_text(runner,encoding="utf-8",newline="\n")
fix = (previous/"v111_normalize.py").read_text(encoding="utf-8").replace("v11.1 response","v11.2 response")
fix = fix.replace("import ledger_v111 as ledger","import ledger_v112 as ledger")
current = '        result["targets"].append({**target, "restrictions": kept, "guesses": target.get("guesses", []),'
updated = '''        sanitized = {k: v for k, v in target.items() if k != "guesses"}
        result["targets"].append({**sanitized, "restrictions": kept,'''
assert current in fix
Path("v112_normalize.py").write_text(fix.replace(current,updated),encoding="utf-8",newline="\n")
verify = (previous/"verify_v111.py").read_text(encoding="utf-8").replace("v111_runner","v112_runner")
anchor = '                b2 = row["calls"]["B2"]'
assert anchor in verify
verify = verify.replace(anchor,'''                a1 = row["calls"]["A1"]
                assert all("guesses" not in target for target in a1["normalized"]["targets"])
                assert all("guesses" not in target for target in row["record"]["targets"])
                b2 = row["calls"]["B2"]''')
Path("verify_v112.py").write_text(verify,encoding="utf-8",newline="\n")
for name in ("idle","test","publish"):
    path = previous / ({"idle":"idle_v111.py","test":"test_v111_runner.py","publish":"publish_v111_private.py"}[name])
    txt=path.read_text(encoding="utf-8").replace("v111_runner","v112_runner").replace("TestV111","TestV112Inherited")
    txt=txt.replace('self.assertEqual(out["targets"][0]["guesses"],[2009])','self.assertNotIn("guesses",out["targets"][0])')
    txt=txt.replace("chain-v111-20261124","chain-v112-20261124").replace("Archive v11.1 stepwise","Archive v11.2 stepwise")
    filename=path.name.replace("v111","v112")
    Path(filename).write_text(txt,encoding="utf-8",newline="\n")
inherited=(previous/"test_inherited_v111.py").read_text(encoding="utf-8").replace("v111_runner","v112_runner")
Path("test_inherited_v112.py").write_text(inherited,encoding="utf-8",newline="\n")
pub=(previous/"publish_v111_public.py").read_text(encoding="utf-8").replace("v111","v112").replace("v11.1 chain","v11.2 chain")
Path("publish_v112_public.py").write_text(pub,encoding="utf-8",newline="\n")
