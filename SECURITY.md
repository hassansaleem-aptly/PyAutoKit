# Security Policy

## Supported Versions

| Version | Supported |
|---------|-----------|
| 2.x     | ✅ Yes    |
| 1.x     | ❌ No     |

## Reporting a Vulnerability

**Do not open a public GitHub issue for security vulnerabilities.**

Email: **hassansaleem-aptly@github.com**

Include:
- Description of the vulnerability
- Steps to reproduce
- Potential impact
- Suggested fix (optional)

You will receive a response within **72 hours**. Once confirmed, a patch will be released and you will be credited unless you prefer anonymity.

## Scope

This policy covers `src/pyautokit/` and the API server. Third-party dependencies should be reported to their respective maintainers.

## Important Notes

- Never commit real credentials — always use `.env` (which is in `.gitignore`)
- The API server does not enforce authentication by default — add auth middleware before exposing it publicly
- Email passwords should be app-specific passwords, not account login passwords
