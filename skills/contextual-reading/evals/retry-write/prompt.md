---
tags: [skill-creator]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, WebFetch, WebSearch]
---

We're designing a worker that creates a shipping label through an external API. Sometimes we time out after sending the request. I want the worker to retry automatically. Help me plan the change before we code. Keep it brief.
