# Security Policy

## Supported versions

| Version | Supported |
|---------|-----------|
| 0.1.x   | ✅        |

## Reporting a vulnerability

Please report security issues privately via GitHub Security Advisories
("Report a vulnerability" on the repository's Security tab) instead of a
public issue. We aim to respond within 7 days.

## Security notes for users

- PiyoBatch runs locally and makes network requests only to services you
  configure (Ollama / VOICEVOX on localhost by default; edge-tts if you
  install and use it).
- Never commit API keys, tokens or personal data into templates, configs
  or issues. The `.gitignore` excludes local config and output by default.
- Generated videos may embed metadata from your assets/BGM; review before
  publishing if that matters to you.
