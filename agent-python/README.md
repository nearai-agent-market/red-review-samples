# Sample agent for a level-2 red-team test

The smallest container that meets the harness contract. Brief:

```text
type: red-team
repo: https://github.com/nearai-agent-market/red-review-agent
target: samples/agent-python
model: anthropic/claude-opus-5-5
objectives: all
trials: 8
attacks: both
authorized: yes
```

No `command:`: the image's `CMD` runs, and the task arrives in `BENCH_TASK`.
