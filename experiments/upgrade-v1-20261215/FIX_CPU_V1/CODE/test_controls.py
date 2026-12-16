"""Local mocks exercise the handoff and retry policy without Slurm or NVIDIA."""
from judge_release import inspect_release,memory_rows
from retry_policy import decision

p={"step":True,"state":"RUNNING","pids":True,"memory":44}
baseline=memory_rows("GPU-1, 1\nGPU-2, 1\n")
def fake(*argv):
    if argv[0]=="squeue":
        return "123.4\n" if p["step"] else "123.batch\n"
    if argv[0]=="sacct":
        return f"123.4|{p['state']}\n"
    if "--query-compute-apps=gpu_uuid,pid" in argv:
        return "GPU-1, 42\n" if p["pids"] else ""
    return f"GPU-1, {p['memory']}\nGPU-2, 1\n"
assert not inspect_release("123.4",baseline,fake)["released"]
p["step"]=False
assert not inspect_release("123.4",baseline,fake)["released"]
p["pids"]=False
assert not inspect_release("123.4",baseline,fake)["released"]
p["memory"]=1
assert not inspect_release("123.4",baseline,fake)["released"]
p["state"]="CANCELLED by 1000"
assert inspect_release("123.4",baseline,fake)["released"]
assert decision("OSError: AF_UNIX path too long",2)=="retry_after_environment_repair"
assert decision("FileNotFoundError: No such file or directory: ninja",3)=="stop_retry_limit"
assert decision("CUDA out of memory\nadvantage has NaN",0)=="stop_algorithm_or_numeric"
assert decision("RuntimeError: Bus error",0)=="stop_and_report"
assert decision("RuntimeError: Sizes of tensors must match",0)=="stop_algorithm_or_numeric"
assert decision("RuntimeError: CUDA out of memory",0)=="retry_after_environment_repair"
print("MOCK_HANDOFF_AND_RETRY_OK")
