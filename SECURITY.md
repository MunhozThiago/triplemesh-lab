# Security policy

This project handles radio identities, Wi-Fi connectivity, and firmware image
selection. Report vulnerabilities privately to the repository maintainers
before opening a public issue. Do not publish private keys, credentials,
channel material, node databases, or raw device exports.

The simulator gate must remain unable to open the physical Heltec endpoint.
Changes to endpoint guards, image verification, rollback, or secret redaction
require focused tests and review.
