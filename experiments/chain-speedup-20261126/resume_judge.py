"""Count native exact receipt reuse without changing request or retry behavior."""
from threading import Lock

from chain_extractor_v2 import judge


class ResumeJudge:
    def __init__(self, post=None, on_progress=None):
        self.post = post
        self.on_progress = on_progress
        self.lock = Lock()
        self.reused = 0
        self.new = 0

    def __call__(self, folder, key, prompt, payload, cfg, max_retries=0):
        if max_retries != 0:
            raise ValueError("The frozen checked pipeline owns retries")
        existing = (folder / f"{key}.1.json").is_file()
        result = judge(folder, key, prompt, payload, cfg, post=self.post, max_retries=max_retries)
        with self.lock:
            self.reused += int(existing)
            self.new += int(not existing)
            if self.on_progress and (self.reused + self.new) % 50 == 0:
                self.on_progress(self.reused, self.new)
        return result
