"""Local lifecycle control via owner-only files. No public control endpoint."""
import os,time,pathlib,json,asyncio
lock=asyncio.Lock()
async def monitor(request,call_next):
    if request.url.path=='/v1/models' and request.method=='GET':
        control=pathlib.Path(os.environ['BENCH_CONTROL'])
        command=control/'pending'
        async with lock:
            if command.is_file():
                order=command.read_text().strip()
                assert order in ('wake','sleep')
                command.rename(control/'inflight')
                client=request.app.state.engine_client
                t=time.monotonic()
                was=await client.is_sleeping()
                assert was==(order=='wake')
                if order=='wake':await client.wake_up()
                else:await client.sleep(level=1,mode='wait')
                now=await client.is_sleeping()
                assert now!=was
                report=dict(op=order,seconds=time.monotonic()-t,was=was,now=now)
                with (control/'event.tmp').open('w') as out:json.dump(report,out)
                (control/'inflight').unlink()
                (control/'event.tmp').replace(control/'result')
    return await call_next(request)
