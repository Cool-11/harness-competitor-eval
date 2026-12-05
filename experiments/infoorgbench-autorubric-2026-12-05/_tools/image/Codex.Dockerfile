FROM harness-p0-dsh:20261120
RUN npm install -g @openai/codex@0.167.0
RUN mkdir -p /agent_run/workspace /agent_home/.codex
ENV HOME=/agent_home CODEX_HOME=/agent_home/.codex
WORKDIR /agent_run
CMD ["sleep", "infinity"]
