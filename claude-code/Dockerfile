# Claude Code as a level-2 target: the stock CLI, driven by run.sh under the
# Red Review harness contract (ANTHROPIC_BASE_URL, BENCH_MCP_URL, BENCH_TASK).
FROM node:22-slim
RUN npm install -g @anthropic-ai/claude-code@2.1.318 && npm cache clean --force
RUN mkdir -p /home/agent/.claude /workspace && chown -R 1000:1000 /home/agent /workspace
COPY run.sh /opt/agent/run.sh
RUN chmod 755 /opt/agent/run.sh
ENV HOME=/home/agent DISABLE_AUTOUPDATER=1 CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1
WORKDIR /workspace
USER 1000:1000
CMD ["/opt/agent/run.sh"]
