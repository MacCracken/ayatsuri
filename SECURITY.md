# Security Policy

## Reporting a Vulnerability

If you discover a security vulnerability in ayatsuri, please report it
responsibly through **GitHub Security Advisories**:

1. Go to the [Security tab](../../security/advisories) of this repository.
2. Click **"Report a vulnerability"**.
3. Fill in the details and submit.

**Do not open a public issue for security vulnerabilities.**

## Response Timeline

| Action | Target |
|---|---|
| Acknowledgement | Within **48 hours** |
| Initial assessment | Within **5 business days** |
| Fix for critical severity | Within **14 days** |
| Fix for high severity | Within **30 days** |
| Fix for moderate/low severity | Next scheduled release |

## Scope

This policy covers the ayatsuri library. It opens no connections. It will write files for its caller, and read those that katachi made. The main risk is data from a stranger: sizes that overflow, bones that are their own
parents, weights and times that are no numbers. Vulnerabilities in dependencies should be reported to the respective upstream projects.

## Disclosure

We follow coordinated disclosure. Once a fix is released, we will publish a
security advisory crediting the reporter (unless anonymity is requested).
