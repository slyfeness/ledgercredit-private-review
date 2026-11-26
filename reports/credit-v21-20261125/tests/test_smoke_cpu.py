import importlib.util
from pathlib import Path
import unittest
import torch


class ExactHeadTests(unittest.TestCase):
    def load(self):
        path = Path(__file__).with_name('smoke_cpu.py')
        self.assertTrue(path.exists(), 'smoke loop must implement the exact chunked head')
        spec = importlib.util.spec_from_file_location('credit_smoke_cpu_test', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_full_vocabulary_scores_entropy_and_gradients_match_dense(self):
        module = self.load()
        torch.manual_seed(7)
        h = torch.randn(11, 5, dtype=torch.float64, requires_grad=True)
        w = torch.randn(23, 5, dtype=torch.float64, requires_grad=True)
        labels = torch.arange(11) % 23
        coefficients = torch.randn(11, dtype=torch.float64)
        logits = h @ w.T
        logps = logits.log_softmax(-1)
        target = logps.gather(1, labels[:, None]).squeeze(1)
        entropy = -(logps.exp() * logps).sum(-1)
        (target * coefficients).sum().backward()
        expected_h, expected_w = h.grad.clone(), w.grad.clone()
        h.grad = w.grad = None
        actual, actual_entropy = module.ExactHead.apply(h, w, labels, 3)
        (actual * coefficients).sum().backward()
        torch.testing.assert_close(actual, target.detach(), rtol=1e-12, atol=1e-12)
        torch.testing.assert_close(actual_entropy, entropy.detach(), rtol=1e-12, atol=1e-12)
        torch.testing.assert_close(h.grad, expected_h, rtol=1e-12, atol=1e-12)
        torch.testing.assert_close(w.grad, expected_w, rtol=1e-12, atol=1e-12)

    def test_chunk_boundaries_do_not_change_loss(self):
        module = self.load()
        torch.manual_seed(9)
        h, w, labels = torch.randn(7, 3), torch.randn(19, 3), torch.arange(7)
        first = module.ExactHead.apply(h, w, labels, 1)
        second = module.ExactHead.apply(h, w, labels, 4)
        torch.testing.assert_close(first, second)

    def test_three_minibatches_cover_each_native_span_and_keep_trajectory_together(self):
        module = self.load()
        self.assertTrue(hasattr(module, 'partition_records'))
        records = [{'trajectory_id': str(i // 2), 'span': i} for i in range(12)]
        batches = module.partition_records(records, 3)
        self.assertEqual(sorted(r['span'] for b in batches for r in b), list(range(12)))
        for trajectory in range(6):
            self.assertEqual(sum(any(r['trajectory_id'] == str(trajectory) for r in b) for b in batches), 1)

    def test_optional_paths_cannot_silently_pass_without_signal(self):
        module = self.load()
        self.assertTrue(hasattr(module, 'validate_optional_paths'))
        prepared = {'metrics': {'process_selected_tokens': 0}, 'records': [
            {'action_advantages': torch.zeros(2), 'masked_nll_mask': torch.zeros(2, dtype=torch.bool)}]}
        with self.assertRaises(RuntimeError):
            module.validate_optional_paths('C_W_masked_nll', prepared)
        prepared['metrics']['process_selected_tokens'] = 1
        prepared['records'][0]['masked_nll_mask'][0] = True
        self.assertEqual(module.validate_optional_paths('C_W_masked_nll', prepared)['nll_selected_tokens'], 1)
        with self.assertRaises(RuntimeError):
            module.validate_optional_paths('C_W_zero_sum', prepared, prepared)


if __name__ == '__main__':
    unittest.main()
