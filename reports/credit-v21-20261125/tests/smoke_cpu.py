"""Private full-token CPU mechanism smoke; run only inside its Slurm job.

No downloaded parameters, token filtering, approximate softmax, or model calls
outside the random tiny Qwen model. Full native causal contexts are retained.
"""
import argparse
from copy import deepcopy
import gc
import hashlib
import json
import os
from pathlib import Path
import time
import traceback

import torch


class ExactHead(torch.autograd.Function):
    """Exact complete-vocabulary log probabilities with recomputed backward."""
    @staticmethod
    def forward(ctx, hidden, weight, labels, chunk_size):
        if hidden.ndim != 2 or weight.ndim != 2 or hidden.shape[1] != weight.shape[1]:
            raise ValueError('hidden and vocabulary weights require matching 2D dimensions')
        if labels.shape != (hidden.shape[0],) or chunk_size < 1:
            raise ValueError('one token label per hidden row and positive chunk size required')
        values = hidden.new_empty(hidden.shape[0])
        entropy = hidden.new_empty(hidden.shape[0])
        for start in range(0, len(hidden), chunk_size):
            stop = min(start + chunk_size, len(hidden))
            logits = hidden[start:stop] @ weight.T
            logprobs = logits.log_softmax(-1)
            values[start:stop] = logprobs.gather(1, labels[start:stop, None]).squeeze(1)
            entropy[start:stop] = -(logprobs.exp() * logprobs).sum(-1)
        ctx.save_for_backward(hidden, weight, labels)
        ctx.chunk_size = chunk_size
        ctx.mark_non_differentiable(entropy)
        return values, entropy

    @staticmethod
    def backward(ctx, grad_values, grad_entropy):
        hidden, weight, labels = ctx.saved_tensors
        grad_hidden = torch.empty_like(hidden) if ctx.needs_input_grad[0] else None
        grad_weight = torch.zeros_like(weight) if ctx.needs_input_grad[1] else None
        for start in range(0, len(hidden), ctx.chunk_size):
            stop = min(start + ctx.chunk_size, len(hidden))
            h = hidden[start:stop]
            derivative = (h @ weight.T).softmax(-1)
            derivative.mul_(-grad_values[start:stop, None])
            derivative.scatter_add_(1, labels[start:stop, None], grad_values[start:stop, None])
            if grad_hidden is not None:
                grad_hidden[start:stop] = derivative @ weight
            if grad_weight is not None:
                grad_weight.add_(derivative.T @ h)
        return grad_hidden, grad_weight, None, None


class TinyNativeScorer(torch.nn.Module):
    def __init__(self, model, chunk_size):
        super().__init__()
        self.lm = model
        self.chunk_size = chunk_size

    def forward(self, ids, positions, observe_entropy=True):
        if ids.shape[0] != 1 or bool((positions < 1).any()):
            raise ValueError('native actions must have a causal predecessor')
        output = self.lm.model(input_ids=ids, use_cache=False, return_dict=True)
        hidden = output.last_hidden_state[0].index_select(0, positions - 1)
        labels = ids[0].index_select(0, positions)
        return ExactHead.apply(hidden, self.lm.lm_head.weight, labels, self.chunk_size)


def model_config(source, hidden_size):
    from transformers import AutoConfig
    cfg = AutoConfig.from_pretrained(source, local_files_only=True, trust_remote_code=False).get_text_config()
    head_dim = hidden_size // 4
    if hidden_size % 4 or hidden_size < 16:
        raise ValueError('tiny hidden size must be a multiple of four and at least 16')
    # Actual Qwen3.5 first two text layers are linear attention; no dense substitute.
    values = dict(num_hidden_layers=2, hidden_size=hidden_size, intermediate_size=hidden_size * 2,
                  num_attention_heads=4, num_key_value_heads=2, head_dim=head_dim,
                  linear_num_key_heads=4, linear_num_value_heads=4,
                  linear_key_head_dim=head_dim, linear_value_head_dim=head_dim,
                  layer_types=['linear_attention', 'linear_attention'], use_cache=False,
                  tie_word_embeddings=True, attention_dropout=0.0)
    for key, value in values.items():
        setattr(cfg, key, value)
    return cfg


def make_model(cfg, seed, chunk_size):
    from transformers import Qwen3_5ForCausalLM
    torch.manual_seed(seed)
    model = TinyNativeScorer(Qwen3_5ForCausalLM(deepcopy(cfg)).float().cpu(), chunk_size)
    model.eval()
    return model


def key(record):
    return (record['trajectory_id'], record['axis_start'], record['axis_end'])


def score_record(model, record):
    ids = torch.tensor([record['prompt_ids'] + record['completion_ids']], dtype=torch.long)
    positions = torch.tensor(record['action_offsets'], dtype=torch.long) + len(record['prompt_ids'])
    return model(ids, positions, observe_entropy=True)


def partition_records(records, count):
    """Fixed trajectory minibatches; every native span is used exactly once."""
    batches = [[] for _ in range(count)]
    assignments = {}
    for record in records:
        tid = record['trajectory_id']
        if tid not in assignments:
            assignments[tid] = len(assignments) % count
        batches[assignments[tid]].append(record)
    if any(not batch for batch in batches):
        raise ValueError('each optimizer minibatch requires at least one trajectory')
    return batches


def emit(value):
    print(json.dumps(value, ensure_ascii=False, allow_nan=False), flush=True)


def save_json(path, value):
    temp = path.with_suffix(path.suffix + '.partial')
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    temp.replace(path)


def configurations():
    from ledger_grpo.credit.config import CreditConfig, PRESETS
    out = {name: CreditConfig.from_preset(name) for name in PRESETS}
    out.update(C_W_privileged=CreditConfig(privileged=True), C_W_masked_nll=CreditConfig(process_sup='masked_nll'),
               C_W_zero_sum=CreditConfig(process_sup='zero_sum'), C_W_q05=CreditConfig(ledger_sample_q=.5))
    return out


def validate_optional_paths(name, prepared, unaugmented=None):
    result = {}
    if name == 'C_W_masked_nll':
        count = sum(int(r['masked_nll_mask'].sum()) for r in prepared['records'])
        if prepared['metrics']['process_selected_tokens'] <= 0 or count <= 0:
            raise RuntimeError('masked_nll special groups selected no generated tokens')
        result['nll_selected_tokens'] = count
    if name == 'C_W_zero_sum':
        if unaugmented is None or len(unaugmented['records']) != len(prepared['records']):
            raise RuntimeError('zero_sum requires an otherwise identical unaugmented comparison')
        count = sum(int(((left['action_advantages'] - right['action_advantages']).abs() > 1e-12).sum())
                    for left, right in zip(prepared['records'], unaugmented['records'], strict=True))
        if count <= 0:
            raise RuntimeError('zero_sum special groups added no nonzero generated-token signal')
        result['zero_sum_nonzero_signal_tokens'] = count
        result['zero_sum_nonzero_signal_units'] = sum(
            abs(left['A'][unit] - right['A'][unit]) > 1e-12
            for left, right in zip(prepared.get('credits', []), unaugmented.get('credits', []), strict=True)
            for unit in left['A'])
    return result


def run(args):
    from ledger_grpo.credit.config import CreditConfig
    from ledger_grpo.credit.training import prepare_credit_native_records, credit_token_loss
    torch.set_num_threads(args.threads)
    torch.set_num_interop_threads(1)
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    raw_digest = hashlib.sha256(Path(args.bundle).read_bytes()).hexdigest()
    bundle = torch.load(args.bundle, map_location='cpu', weights_only=False)
    native, groups = bundle['native'], bundle['groups']
    maximum = bundle['max_generated_tokens']
    cfg = model_config(args.model_config, args.hidden_size)
    configuration_digest = hashlib.sha256(json.dumps(cfg.to_dict(), sort_keys=True).encode()).hexdigest()
    available = configurations()
    selected_names = args.presets or list(available)
    if any(name not in available for name in selected_names):
        raise ValueError('unknown smoke preset')
    manifest = dict(job_id=os.environ.get('SLURM_JOB_ID'), input_sha256=raw_digest,
        model_class='Qwen3_5ForCausalLM', text_config=cfg.to_dict(), seed=args.seed,
        random_initialization=True, pretrained_weights_loaded=False, hidden_size=args.hidden_size,
        full_vocabulary=True, vocabulary_size=cfg.vocab_size, action_chunk_size=args.chunk_size,
        dropped_generated_tokens=0, dropped_context_tokens=0, retokenized=False,
        old_policy='frozen initial tiny policy', sampling_policy='same initial tiny policy: recorded sampling logprobs absent',
        original_sampler_logprob_comparison_available=False, online_judge_calls=0, threads=args.threads,
        steps_per_configuration=args.steps, selected_configurations=selected_names, max_generated_tokens=maximum,
        step_partition='three trajectory minibatches; their union covers the full original batch once',
        denominator_scope='fixed original rollout batch, shared across all optimizer minibatches',
        objective_entrypoint='credit.training.credit_token_loss, exact native scorer; production worker frozen-old covered separately')
    save_json(output / 'SMOKE_MANIFEST.json', manifest)
    baseline = prepare_credit_native_records(native, groups, config=CreditConfig.from_preset('A'),
                                             max_generated_tokens=maximum, sampling_seed=args.seed)
    records = baseline['records']
    counts = dict(trajectories=len(native), native_spans=len(records),
                  generated_tokens=baseline['global_token_count'],
                  merged_causal_tokens=sum(len(r['prompt_ids']) + len(r['completion_ids']) for r in records),
                  native_prompt_tokens=sum(len(s['prompt_ids']) for t in native for s in t['segments']))
    manifest.update(counts)
    emit(dict(phase='prepared', **counts))
    if args.preflight_only:
        model = make_model(cfg, args.seed, args.chunk_size)
        record = max(records, key=lambda r: len(r['prompt_ids']) + len(r['completion_ids']))
        started = time.monotonic()
        current, entropy = score_record(model, record)
        forward_seconds = time.monotonic() - started
        loss = -current.mean()
        loss.backward()
        total_seconds = time.monotonic() - started
        finite = bool(torch.isfinite(loss)) and all(bool(torch.isfinite(p.grad).all())
            for p in model.parameters() if p.grad is not None)
        context = len(record['prompt_ids']) + len(record['completion_ids'])
        actions = len(record['action_offsets'])
        ratio = max(counts['merged_causal_tokens'] / context, counts['generated_tokens'] / actions)
        result = dict(state='completed' if finite else 'failed', all_finite=finite,
                      largest_native_input_tokens=context, generated_tokens=actions,
                      forward_seconds=forward_seconds, backward_seconds=total_seconds-forward_seconds,
                      total_seconds=total_seconds, loss=float(loss.detach()),
                      estimated_seconds_all_13_configs_plus_initial_old=(13*total_seconds+forward_seconds)*ratio,
                      estimate_basis='single largest native input, scaled by max(context ratio, action ratio); uncertain',
                      ratio=ratio, hidden_size=args.hidden_size, action_chunk_size=args.chunk_size,
                      original_full_batch=counts, parameters=sum(p.numel() for p in model.parameters()))
        try:
            import resource
            result['peak_rss_kib'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        except ImportError:
            pass
        save_json(output / 'PREFLIGHT.json', result)
        save_json(output / 'SMOKE_MANIFEST.json', manifest)
        emit(dict(phase='largest_native_preflight', **result))
        if not finite:
            raise RuntimeError('largest-input preflight has nonfinite outputs or gradients')
        return
    # Fail before expensive model scoring if any real-ledger preset or optional
    # path cannot be prepared with complete generated-token coverage.
    preparation_checks = {}
    for name, credit_cfg in available.items():
        prepared = prepare_credit_native_records(native, groups, config=credit_cfg,
            max_generated_tokens=maximum, training_step=0, sampling_seed=args.seed)
        if prepared['global_token_count'] != baseline['global_token_count']:
            raise RuntimeError('preset preparation omitted original generated tokens: ' + name)
        unaugmented = (prepare_credit_native_records(native, groups, config=available['C_W'],
            max_generated_tokens=maximum, training_step=0, sampling_seed=args.seed) if name == 'C_W_zero_sum' else None)
        check = validate_optional_paths(name, prepared, unaugmented)
        preparation_checks[name] = dict(generated_tokens=prepared['global_token_count'],
            unmatched_units=prepared['metrics']['unmatched_units'],
            sampled_groups=prepared['metrics']['sampled_groups'], group_count=prepared['metrics']['group_count'], **check)
        if name == 'C_W_q05' and not 0 < prepared['metrics']['sampled_groups'] < prepared['metrics']['group_count']:
            raise RuntimeError('q=.5 smoke must exercise both selected and unselected groups')
        del prepared, unaugmented
    save_json(output / 'PREPARATION_CHECKS.json', preparation_checks)
    emit(dict(phase='all_13_credit_preparations_passed', checks=preparation_checks))
    old_path = Path(args.old_probs) if args.old_probs else output / 'frozen_old_probs.pt'
    fingerprint = dict(input_sha256=raw_digest, config_sha256=configuration_digest, seed=args.seed)
    if old_path.exists():
        cached = torch.load(old_path, map_location='cpu', weights_only=False)
        if cached['fingerprint'] != fingerprint:
            raise ValueError('frozen old-probability cache does not match input/config/seed')
        old_probs = cached['old_probs']
        emit(dict(phase='loaded_frozen_old_probabilities', spans=len(old_probs)))
    else:
        model = make_model(cfg, args.seed, args.chunk_size)
        old_probs = {}
        old_started = time.monotonic()
        with torch.no_grad():
            for index, record in enumerate(records):
                values, _ = score_record(model, record)
                if not bool(torch.isfinite(values).all()):
                    raise RuntimeError('initial policy log probabilities are nonfinite')
                old_probs[key(record)] = values.detach().clone()
                if index % 5 == 0 or index + 1 == len(records):
                    emit(dict(phase='freezing_old', span=index+1, spans=len(records), seconds=time.monotonic()-old_started))
        old_path.parent.mkdir(parents=True, exist_ok=True)
        temporary = old_path.with_suffix('.partial.' + str(os.getpid()))
        torch.save(dict(fingerprint=fingerprint, old_probs=old_probs), temporary)
        temporary.replace(old_path)
        manifest['freeze_old_seconds'] = time.monotonic() - old_started
        del model
        gc.collect()
    if sum(len(v) for v in old_probs.values()) != baseline['global_token_count']:
        raise RuntimeError('frozen old probabilities do not cover every generated token')
    save_json(output / 'SMOKE_MANIFEST.json', manifest)
    if args.freeze_only:
        emit(dict(phase='frozen_old_complete', spans=len(old_probs), generated_tokens=baseline['global_token_count']))
        return
    reports = []
    for name in selected_names:
        credit_cfg = available[name]
        prepared = prepare_credit_native_records(native, groups, config=credit_cfg,
            max_generated_tokens=maximum, training_step=0, sampling_seed=args.seed)
        if prepared['global_token_count'] != baseline['global_token_count']:
            raise RuntimeError('a credit preset dropped generated tokens')
        model = make_model(cfg, args.seed, args.chunk_size)
        optimizer = torch.optim.AdamW(model.parameters(), lr=1e-6, weight_decay=0.)
        report = dict(configuration=name, credit_config=credit_cfg.to_params(), steps=[],
                      credit_metrics=prepared['credit_metrics'], state='running',
                      optional_path_checks=preparation_checks[name])
        denom = prepared['loss_denominator']
        credit_by_id = {tr.traj_id: credit for tr, credit in zip(
            [tr for group in groups for tr in group], prepared['credits'], strict=True)}
        changed = sum(int(((r['action_advantages'] - credit_by_id[r['trajectory_id']]['A_hat']).abs() > 1e-12).sum())
                      for r in prepared['records'])
        report['advantage_changed_token_fraction'] = changed / prepared['global_token_count']
        frozen_advantages = [r['action_advantages'].clone() for r in prepared['records']]
        minibatches = partition_records(prepared['records'], args.steps)
        report['minibatches'] = [dict(trajectory_ids=list(dict.fromkeys(r['trajectory_id'] for r in batch)),
                                    native_spans=len(batch), generated_tokens=sum(len(r['action_offsets']) for r in batch),
                                    merged_causal_tokens=sum(len(r['prompt_ids']) + len(r['completion_ids']) for r in batch))
                                for batch in minibatches]
        observed_total = 0
        for step, minibatch in enumerate(minibatches, 1):
            started = time.monotonic()
            optimizer.zero_grad(set_to_none=True)
            loss_sum = entropy_sum = auxiliary_sum = actual_auxiliary_sum = 0.
            token_count = clipped = 0
            for index, record in enumerate(minibatch):
                current, entropy = score_record(model, record)
                old = old_probs[key(record)]
                result = credit_token_loss(current, old, record['action_advantages'], record['action_mask'],
                    loss_denominator=denom, sampled_logprobs=old,
                    baseline_advantages=record['baseline_advantages'], ledger_selected=record['ledger_selected'],
                    ledger_sample_q=credit_cfg.ledger_sample_q, ledger_sample_correction=credit_cfg.ledger_sample_correction,
                    masked_nll_mask=record['masked_nll_mask'], process_tau=credit_cfg.process_tau)
                if not bool(torch.isfinite(result['loss'])):
                    raise RuntimeError('nonfinite smoke loss')
                result['loss'].backward()
                loss_sum += float(result['loss_numerator'].detach())
                entropy_sum += float(entropy.sum())
                auxiliary = float(result['auxiliary_loss_numerator'])
                auxiliary_sum += auxiliary
                if record['ledger_selected']:
                    actual_auxiliary_sum += credit_cfg.process_tau * auxiliary / (
                        credit_cfg.ledger_sample_q if credit_cfg.ledger_sample_correction else 1.)
                token_count += int(record['action_mask'].sum())
                clipped += int(result['ppo_clip_count'])
                del current, entropy, result
                if index % 5 == 0 or index + 1 == len(minibatch):
                    emit(dict(phase='backward', configuration=name, step=step, span=index+1,
                              spans=len(minibatch), seconds=time.monotonic()-started))
            if token_count != sum(len(r['action_offsets']) for r in minibatch):
                raise RuntimeError('smoke backward omitted or duplicated policy tokens')
            observed_total += token_count
            finite = all(bool(torch.isfinite(p.grad).all()) for p in model.parameters() if p.grad is not None)
            norm = float(torch.nn.utils.clip_grad_norm_(model.parameters(), 1.))
            if not finite or not torch.isfinite(torch.tensor(norm)):
                raise RuntimeError('nonfinite smoke gradients')
            optimizer.step()
            if any(not torch.equal(a, r['action_advantages']) for a, r in zip(frozen_advantages, prepared['records'])):
                raise RuntimeError('advantages changed across PPO steps')
            step_report = dict(step=step, loss=loss_sum/denom, gradient_norm=norm, all_finite=finite,
                seconds=time.monotonic()-started, generated_tokens=token_count, entropy=entropy_sum/token_count,
                ppo_clip_fraction=clipped/token_count, auxiliary_nll=auxiliary_sum/denom,
                auxiliary_loss_component=actual_auxiliary_sum/denom, loss_denominator=denom)
            report['steps'].append(step_report)
            save_json(output / (name + '.json'), report)
            emit(dict(phase='optimizer_completed', configuration=name, **step_report))
        if observed_total != baseline['global_token_count']:
            raise RuntimeError('three optimizer minibatches did not cover the entire original batch')
        if name == 'C_W_masked_nll' and not any(s['auxiliary_nll'] > 0 for s in report['steps']):
            raise RuntimeError('masked_nll smoke never produced a positive auxiliary NLL')
        report['state'] = 'completed'
        report['total_generated_tokens_across_three_steps'] = observed_total
        report['total_native_spans_across_three_steps'] = sum(len(batch) for batch in minibatches)
        report['total_merged_causal_tokens_across_three_steps'] = sum(b['merged_causal_tokens'] for b in report['minibatches'])
        observed_keys = [key(r) for batch in minibatches for r in batch]
        report['coverage_exactly_once'] = (len(observed_keys) == len(set(observed_keys)) == len(prepared['records'])
                                          and set(observed_keys) == {key(r) for r in prepared['records']})
        if not report['coverage_exactly_once']:
            raise RuntimeError('native span coverage is not exactly once')
        save_json(output / (name + '.json'), report)
        reports.append(report)
        save_json(output / 'SMOKE_RESULTS.json', reports)
        del model, optimizer, prepared
        gc.collect()
    emit(dict(phase='completed', configurations=len(reports), optimizer_steps=sum(len(r['steps']) for r in reports)))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--bundle', required=True)
    parser.add_argument('--model-config', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--old-probs')
    parser.add_argument('--hidden-size', type=int, default=32)
    parser.add_argument('--chunk-size', type=int, default=32)
    parser.add_argument('--threads', type=int, default=24)
    parser.add_argument('--seed', type=int, default=20261125)
    parser.add_argument('--steps', type=int, default=3)
    parser.add_argument('--presets', nargs='*')
    parser.add_argument('--preflight-only', action='store_true')
    parser.add_argument('--freeze-only', action='store_true')
    args = parser.parse_args()
    try:
        run(args)
    except Exception as exc:
        Path(args.output).mkdir(parents=True, exist_ok=True)
        save_json(Path(args.output)/'FAILED.json', dict(error=type(exc).__name__ + ': ' + str(exc),
                                                      traceback=traceback.format_exc(), online_judge_calls=0))
        raise


if __name__ == '__main__':
    main()
