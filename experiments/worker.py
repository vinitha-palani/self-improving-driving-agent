"""Bounded JSON-lines connection to the existing local MLX worker."""
import json
import os
import queue
import subprocess
import threading


class LocalWorker:
    def __init__(self, root, config, output):
        self.timeout = config['timeout_s']
        self.log = (output / 'worker.stderr.log').open('a')
        env = dict(os.environ, HF_HOME=str(root / '.model-cache'), HF_HUB_OFFLINE='1')
        command = [str(root / config['python']), str(root / 'feasibility/model_worker.py')]
        if 'model' in config:
            if not config.get('revision'):
                raise ValueError('An explicit model requires a pinned revision')
            command += ['--model', config['model'], '--revision', config['revision']]
        self.process = subprocess.Popen(command, stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=self.log, text=True, env=env, cwd=root)
        self.messages = queue.Queue()
        threading.Thread(target=self._read, daemon=True).start()
        try:
            if not self.receive().get('ready'):
                raise RuntimeError('Model worker did not report ready')
        except BaseException:
            self.close()
            raise

    def _read(self):
        for line in self.process.stdout:
            self.messages.put(line)
        self.messages.put(None)

    def receive(self):
        try:
            line = self.messages.get(timeout=self.timeout)
        except queue.Empty as exc:
            raise TimeoutError('Local model worker response timed out') from exc
        if line is None:
            raise RuntimeError('Local model worker exited; see worker.stderr.log')
        data = json.loads(line)
        if 'error' in data:
            raise RuntimeError(data['error'])
        return data

    def decide(self, image, prompt):
        self.process.stdin.write(json.dumps({'image': str(image), 'prompt': prompt})+'\n')
        self.process.stdin.flush()
        result = self.receive()
        raw = result['text']
        normalized = raw.strip().upper().strip('.!')
        valid = normalized in ('STOP', 'GO')
        return dict(action=normalized if valid else 'STOP', raw=raw,
                    invalid=not valid, inference_seconds=result['seconds'])

    def close(self):
        if self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
        self.log.close()
