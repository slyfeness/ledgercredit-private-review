"""Keep fixed-microbatch-1 loss weights when using a packed forward."""
import torch

ROW_TENSORS = {"old_log_prob","log_prob","advantages","response_mask","rollout_is_weights",
               "loss_mat","loss_mask"}

def row_means(fn, **kwargs):
    """Use the existing loss function on each row and average its results."""
    mask = kwargs.get("response_mask", kwargs.get("loss_mask"))
    if mask.shape[0] == 1:
        return fn(**kwargs)
    outputs = [fn(**{key: val[index:index+1] if key in ROW_TENSORS and val is not None else val
                    for key,val in kwargs.items()}) for index in range(mask.shape[0])]
    if isinstance(outputs[0], torch.Tensor):
        return torch.stack(outputs).mean()
    columns = zip(*outputs)
    result = []
    for values in columns:
        if isinstance(values[0], dict):
            result.append({key:sum(v[key] for v in values)/len(values) for key in values[0]})
        else:
            result.append(torch.stack(values).mean())
    return tuple(result)
