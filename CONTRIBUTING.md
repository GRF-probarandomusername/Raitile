# Contributing to Raitile

Thank you for your interest in contributing to *Raitile*! Because the project is currently in its early planning and active development stage, community feedback, ideas, and early testing are hugely appreciated.

This document outlines how you can contribute to the ecosystem and our general development guidelines.

## Ways to Contribute

Even before a full public release, there are several ways you can help shape *Raitile*:

- **Share Ideas & Feedback:** Open an issue to suggest new features, improvements to the store/launcher concepts, or ways we can better support indie developers.

- **Report Bugs:** If you are testing the server discovery, *metadata exchange* scripts, or Go supervisor and encounter a bug, **please report it**.

- **Improve Documentation:** Help us clarify setup instructions, fix typos, or expand technical guides.

- **Submit Code:** Contribute bug fixes, security improvements, or performance optimizations via Pull Requests.

- **Spread the Word:** Star the repository and share the project with other developers who believe in fairer app distribution.

## Development Philosophy

When proposing features or writing code for *Raitile*, please keep our core philosophy in mind:

- **Modularity:** Every tool in the *Raitile ecosystem* (the asset transfer tool, the launcher, and *Raitile Shop*) is designed to work independently. **Avoid creating tight coupling between components unless strictly necessary.**

- **Meaningful Updates: We prioritize security fixes, critical optimizations, and high-impact quality-of-life improvements over minor, superficial changes.**

- **Developer Freedom:** Features should always empower developers and give them **maximum control** over their projects and revenue.

## Use of AI Tools

The use of AI coding assistants (such as ChatGPT, Copilot, Claude, Gemini, etc.) is **allowed** when contributing to *Raitile*, provided you **follow these rules**:

- **Understand Your Code:** **You must fully read, understand, and be able to explain every line of code you submit. Do not blindly copy-paste AI-generated code.**

- **No Careless or Silly Mistakes:** Ensure the code is **properly tested**, actually **solves the problem**, **and does not introduce obvious bugs, hallucinated imports, broken logic, or security flaws** (especially around *mTLS* and *registry handling*).

- **Accountability:** You are **100% responsible** for the quality of your Pull Request. PRs containing unverified, broken, or low-effort "AI slop" will be **closed immediately.**

## How to Submit Changes (Pull Requests)

If you would like to contribute code or documentation updates:

- **Discuss First (For Major Changes):** Before spending time coding a large feature or architectural change, please open an Issue to discuss your idea so we can ensure it aligns with the project's direction.

### Fork & Branch:

- Fork the repository on GitHub.

- Create a new branch from main using a descriptive name (e.g., fix/dns-config-typo or feat/metadata-sync-validation).

## Make Your Changes:

- Keep your commits **focused, atomic, and write clear** commit messages.

- **Follow the existing code style and conventions used** in the Python (Shop/Server/Scripts/) and Go components.

- **Do not commit real certificates, private keys, or production IP addresses. Use dummy/example values (such as 192.0.2.x).**

- **Test Your Work:** Ensure that existing workflows (such as *mutual TLS metadata exchange*) **continue to function without regressions.**

 -**Open a Pull Request:** Submit your PR against the main branch with a clear description of what you changed and why.

## Reporting Bugs

When opening a bug report in the Issues tab, please include as much detail as possible:

- **Component**: Which part of *Raitile* is affected (e.g., Metadata_Exchange.py, Go supervisor, DNS discovery, documentation).

- **Steps to Reproduce**: **A clear step-by-step guide** to trigger the issue.

- **Expected vs. Actual Behavior: What you expected to happen and what actually happened.**

- **Logs / Output**: Any relevant error messages or JSON outputs (please redact sensitive paths or keys).

- **Environment**: Your OS, Python version, and Go version.

## Security & Sensitive Data

Because *Raitile* relies on *mutual* *TLS* (*mTLS*) and *registry synchronization* (known_servers.json, known_users.json), **security is a top priority**:

**Never commit private keys (.key), personal certificates (.crt), or sensitive database registries to the repository.**

If you discover a security vulnerability, **please do not disclose it publicly** in an open issue until we have had a chance to address it. Contact the maintainer directly **through GitHub**.

## License

By contributing to *Raitile*, you agree that your contributions will be licensed under the **GNU General Public License v3.0 (GPLv3)**, in accordance with the project's license.

Thank you for helping build *Raitile*!
