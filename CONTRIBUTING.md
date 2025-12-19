# Contributing to Road Vision Pilot

Thank you for your interest in contributing! This project welcomes contributions from the community.

## Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/YOUR-USERNAME/road-vision-pilot.git
   cd road-vision-pilot
   ```
3. **Create a branch** for your changes:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## Development Setup

### Prerequisites
- Azure subscription
- Python 3.10+
- Node.js 18+
- Azure CLI
- Azure Developer CLI (azd)

### Quick Start with Azure Developer CLI
```bash
# Login to Azure
az login
azd auth login

# Provision and deploy everything
azd up
```

### Manual Setup
See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for detailed instructions.

## Making Changes

### Code Style
- **Python**: Follow PEP 8, use type hints
- **JavaScript/React**: Use ESLint configuration provided
- **Bicep**: Follow Azure naming conventions

### Testing
```bash
# Backend tests
cd backend-api && pytest

# Frontend tests
cd frontend && npm test
```

### Commit Messages
Use conventional commits:
- `feat:` New features
- `fix:` Bug fixes
- `docs:` Documentation changes
- `refactor:` Code refactoring
- `test:` Test additions/changes
- `chore:` Maintenance tasks

Example: `feat: add support for custom detection categories`

## Submitting Changes

1. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```
2. **Create a Pull Request** on GitHub
3. **Wait for review** - maintainers will review your changes
4. **Address feedback** if requested
5. **Merge** - once approved, your PR will be merged!

## Pull Request Guidelines

- Include a clear description of the changes
- Reference any related issues
- Add tests for new features
- Update documentation as needed
- Ensure all tests pass
- Keep PRs focused and reasonably sized

## Reporting Issues

Found a bug or have a feature request?

1. **Search existing issues** to avoid duplicates
2. **Use issue templates** when creating new issues
3. **Provide details**:
   - Steps to reproduce (for bugs)
   - Expected vs actual behavior
   - System information
   - Relevant logs or screenshots

## Code of Conduct

Please read and follow our [Code of Conduct](CODE_OF_CONDUCT.md).

## Questions?

- Check the [README](README.md) and [documentation](docs/)
- Open a discussion on GitHub
- Review existing issues and PRs

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
