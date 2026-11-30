from pathlib import Path
previous=Path(r"C:/Users/24413/.codex/chain-v112-20261124")
source=(previous/"v112_runner.py").read_text(encoding="utf-8").replace("v112_normalize","v113_normalize")
source=source.replace('from v113_normalize import ledger, normalize_action, normalize_b2, checked_b2',
                      'from v113_normalize import ledger, normalize_action, normalize_b2, checked_b2\nfrom v113_cache import same_answer, prefix_delta, prefix_snapshot')
source=source.replace('IDS = ("170", "205", "853", "18", "55", "1190")','IDS = ("270", "299", "319", "301", "405", "183", "233", "342")')
source=source.replace('ledger_v112.py','ledger_v113.py').replace('CONDITIONS_v10.json','CONDITIONS_holdout.json')
source=source.replace('64ddfe7252fbb0b46983408695e51d5ae04a306fff40edda18216bba8e6d44d8',
                      '1fb68e5bd5843206be34b39a8e40b64b0b0b028fa6e827a9fcff9cee335ebbea')
source=source.replace('9d3273f4c2e09f34b087395fdc0bdda3541c9183aecd609146782a8286fd096d',
                      '9bf6ac67b43daf71a6456db1ca88aea536eb2648882aeef2aec4aea748f98c1a')
source=source.replace('!= 85:', '!= 69:').replace('Expected 85 prepared steps','Expected 69 prepared steps')
source=source.replace('# v11.2 小批量运行记录','# v11.3 留出验证运行记录')
source=source.replace('    report += ["", f"A1 丢弃限定', '''
    cache = read(work/"CACHE.json")
    summary = (f"前缀缓存已开启。四副本 token 加权命中率 {cache['hit_rate']:.2%}"
               f"（{cache['hits']:,}/{cache['queries']:,}）。")
    report += ["", summary, "", f"A1 丢弃限定''')
source=source.replace('答案链一致','答案本身一致').replace('sum(a["chain"] == b["chain"] for a, b in pairs)',
             'sum(same_answer(a["chain"]["answer"], b["chain"]["answer"]) for a, b in pairs)')
source=source.replace('答案链按完整对象逐步比较。','仅比较当前答案，两边都为空记为一致。有名字时用 ledger 的 same() 比较。')
source=source.replace('    scheduled = []','    before_cache = prefix_snapshot(service)\n    scheduled = []')
source=source.replace('    metrics = to_report(work, runs, monotonic() - began)',
                      '    cache = prefix_delta(before_cache,prefix_snapshot(service))\n    atomic(work/"CACHE.json",dump(cache)+"\\n")\n    metrics = to_report(work, runs, monotonic() - began)\n    metrics["prefix_cache"] = cache')
assert "prefix_snapshot(service)" in source and '"270", "299"' in source
Path("v113_runner.py").write_text(source,encoding="utf-8",newline="\n")
norm=(previous/"v112_normalize.py").read_text(encoding="utf-8").replace("import ledger_v112 as ledger","import ledger_v113 as ledger")
Path("v113_normalize.py").write_text(norm,encoding="utf-8",newline="\n")
verification=(previous/"verify_v112.py").read_text(encoding="utf-8").replace("v112_runner","v113_runner")
verification=verification.replace('receipt["runs"] == 12 and receipt["stages"] == 170','receipt["runs"] == 16 and receipt["stages"] == 138')
verification=verification.replace('assert len(paths) == 25','assert len(paths) == 33')
Path("verify_v113.py").write_text(verification,encoding="utf-8",newline="\n")
idle=(previous/"idle_v112.py").read_text(encoding="utf-8").replace("v112_runner","v113_runner")
Path("idle_v113.py").write_text(idle,encoding="utf-8",newline="\n")
for name in ("test_v112_runner.py","test_inherited_v112.py"):
    s=(previous/name).read_text(encoding="utf-8").replace("v112_runner","v113_runner")
    Path(name.replace("112","113") if name.startswith("test_inherited") else "test_normalize_v113.py").write_text(s,encoding="utf-8",newline="\n")
