# Security

Please report vulnerabilities privately through GitHub's "Report a vulnerability" (Security tab), not as a public issue.

Design notes:

- No secrets live in the repo or in instance settings; keys come from environment variables.
- The archive step sanitizes digests (local paths, delivery targets, credential-shaped strings) and runs a secret scan on staged changes before every commit. It aborts on a hit.
- CI runs a secret scanner on every push.
