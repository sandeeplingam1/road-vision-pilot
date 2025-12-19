# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |
| < 1.0   | :x:                |

## Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub issues.**

Instead, please report security vulnerabilities via:

1. **GitHub Security Advisories** (preferred):
   - Go to the repository's Security tab
   - Click "Report a vulnerability"
   - Fill out the form with details

2. **Email**: [Create a security email address or use maintainer email]

### What to Include

Please include the following information:

- Type of vulnerability
- Full paths of affected source files
- Location of the affected code (tag/branch/commit or direct URL)
- Step-by-step instructions to reproduce the issue
- Proof-of-concept or exploit code (if possible)
- Impact of the vulnerability and how an attacker might exploit it

### Response Timeline

- We will acknowledge your report within **48 hours**
- We will provide a detailed response within **7 days** with our evaluation and plan
- We will keep you informed of our progress towards a fix
- We may ask for additional information or guidance

### Responsible Disclosure

We kindly ask that you:

- Give us reasonable time to respond before publicly disclosing the issue
- Make a good faith effort to avoid privacy violations, destruction of data, and service interruption
- Not access or modify data that doesn't belong to you

### Security Best Practices

When deploying this system:

- **Never commit** `.env` files or secrets to Git
- **Use Azure Key Vault** for production secrets
- **Enable Azure AD authentication** for all services
- **Use HTTPS/TLS** for all connections
- **Keep dependencies updated** regularly
- **Enable Azure Security Center** for threat detection
- **Implement network security groups** and firewall rules
- **Use managed identities** instead of connection strings where possible
- **Enable audit logging** for all production systems

## Third-Party Dependencies

This project uses various third-party packages. We rely on GitHub's Dependabot to alert us of vulnerabilities in dependencies.

If you discover a vulnerability in a dependency:
1. Check if we're using the latest version
2. Report through normal channels if it affects this project
3. We will update dependencies as quickly as possible
