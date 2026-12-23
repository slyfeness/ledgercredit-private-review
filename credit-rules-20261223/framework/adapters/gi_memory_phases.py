"""Record the GiGPO actor and vLLM allocator separately at rollout phase boundaries."""
import json
import os
from pathlib import Path
import time
import weakref

import torch

def attach_owner(manager, owner):
    if os.environ.get("GO2_GI_MEM_TRACE")=="1":
        manager._memory_owner=weakref.ref(owner)

def _device_storage_bytes(values):
    pointers={}
    def visit(value):
        if isinstance(value,torch.Tensor):
            if value.is_cuda:
                storage=value.untyped_storage()
                pointers[(value.device.index, storage.data_ptr())]=storage.nbytes()
        elif isinstance(value,dict):
            for item in value.values():
                visit(item)
        elif isinstance(value,(list,tuple)):
            for item in value:
                visit(item)
    for item in values:
        visit(item)
    return sum(pointers.values())

def record(manager, event, known_resident_tags=None):
    if os.environ.get("GO2_GI_MEM_TRACE")!="1":
        return
    from collections import defaultdict
    from vllm.device_allocator.cumem import CuMemAllocator

    owner = manager._memory_owner() if hasattr(manager,"_memory_owner") else None
    optimizer = getattr(owner,"actor_optimizer",None)
    reference = getattr(owner,"ref_module_fsdp",None)
    parameters=list(manager.module.parameters())
    weights=_device_storage_bytes([*parameters,*manager.module.buffers()])
    gradients=_device_storage_bytes(p.grad for p in parameters)
    state=_device_storage_bytes(optimizer.state.values()) if optimizer is not None else None
    reference_bytes=_device_storage_bytes([*reference.parameters(),*reference.buffers()]) if reference is not None else None
    reservations=defaultdict(int)
    for item in CuMemAllocator.get_instance().pointer_to_data.values():
        reservations[item.tag]+=item.handle[1]
    allocated=getattr(manager,"_go2_resident_allocator_tags",None) if known_resident_tags is None else known_resident_tags
    if event=="kv_wake_failed_partial_mapping_unknown":
        allocated=None
    if known_resident_tags is not None:
        manager._go2_resident_allocator_tags=tuple(known_resident_tags)
    free,total=torch.cuda.mem_get_info()
    item={"timestamp":time.time(),"rank":torch.distributed.get_rank(),"event":event,
          "cuda_device":torch.cuda.current_device(),"device_used_bytes":total-free,
          "torch_process_allocated_bytes":torch.cuda.memory_allocated(),
          "torch_process_reserved_bytes":torch.cuda.memory_reserved(),"fsdp_actor_weights_bytes":weights,
          "fsdp_actor_gradients_bytes":gradients,"fsdp_optimizer_state_bytes":state,
          "fsdp_reference_weights_bytes":reference_bytes,"vllm_reservation_bytes_by_tag":dict(reservations),
          "vllm_resident_bytes_by_tag":{tag:reservations[tag] for tag in allocated} if allocated is not None else None}
    with (Path(os.environ["GO2_CASE"])/f"memory-phases-rank-{item['rank']}.jsonl").open("a") as out:
        out.write(json.dumps(item,allow_nan=False)+"\n")
