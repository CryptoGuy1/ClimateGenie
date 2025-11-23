# Contributing to ClimateGenie

Thank you for your interest in contributing to ClimateGenie! 🌍

## Ways to Contribute

1. **Report Bugs**: Open an issue with detailed description
2. **Suggest Features**: Open an issue with your proposal
3. **Improve Documentation**: Submit PRs for doc improvements
4. **Add Climate Documents**: Expand the knowledge base
5. **Improve Translations**: Enhance language support
6. **Write Code**: Fork, develop, and submit PRs

## Development Process

1. Fork the repository
2. Clone your fork: `git clone https://github.com/YOUR_USERNAME/climate-genie.git`
3. Create a feature branch: `git checkout -b feature/amazing-feature`
4. Make your changes
5. Commit using conventional commits: `git commit -m 'feat: add amazing feature'`
6. Push to your branch: `git push origin feature/amazing-feature`
7. Open a Pull Request

## Commit Message Convention

We use [Conventional Commits](https://www.conventionalcommits.org/):

- **feat:** New features
- **fix:** Bug fixes
- **docs:** Documentation only changes
- **style:** Code style changes (formatting, etc)
- **refactor:** Code refactoring
- **test:** Adding or updating tests
- **chore:** Build process or tooling changes

**Examples:**
```
feat: add Bengali language support
fix: correct PDF extraction for tables
docs: update API documentation
style: format code with black
refactor: optimize vector search
test: add unit tests for agents
chore: update dependencies
```

## Code Style

### Python
- Follow PEP 8
- Use `black` for formatting: `black src/`
- Use type hints where appropriate
- Add docstrings to functions and classes

### JavaScript/React
- Follow Airbnb style guide
- Use `prettier` for formatting
- Use functional components with hooks
- Add PropTypes or TypeScript types

### General
- Write clear, descriptive variable names
- Comment complex logic
- Keep functions small and focused
- Write tests for new features

## Setting Up Development Environment

```bash
# Backend setup
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Development dependencies

# Frontend setup
cd frontend
npm install

# Install pre-commit hooks
pip install pre-commit
pre-commit install
```

## Running Tests

```bash
# Backend tests
pytest tests/ -v

# Frontend tests
cd frontend
npm test

# Linting
flake8 src/
cd frontend && npm run lint
```

## Adding New Features

### Adding a New Agent
1. Create agent class in `src/agents/`
2. Inherit from `BaseAgent`
3. Implement `process()` method
4. Add to agent orchestrator
5. Update documentation

### Adding Language Support
1. Add language to `LANGUAGE_NAMES` in `config/settings.py`
2. Test translation with sample queries
3. Update documentation with language name

### Adding Document Sources
1. Place documents in appropriate `data/raw/` subdirectory
2. Run processing script: `python scripts/process_documents.py`
3. Verify embeddings created
4. Test retrieval

## Pull Request Guidelines

- **Title**: Clear and descriptive
- **Description**: Explain what and why
- **Tests**: Include tests for new features
- **Documentation**: Update docs if needed
- **Small PRs**: Keep changes focused and reviewable
- **Screenshots**: Add for UI changes

## Code Review Process

1. Submit PR
2. Automated tests run (CI)
3. Maintainer reviews code
4. Address feedback
5. PR merged to `develop` branch
6. Periodically merged to `main`

## Branch Strategy

```
main (production)
  └── develop (integration)
       ├── feature/new-feature
       ├── fix/bug-fix
       └── docs/update-readme
```

- `main`: Production-ready code
- `develop`: Integration branch
- `feature/*`: New features
- `fix/*`: Bug fixes
- `docs/*`: Documentation

## Questions or Issues?

- **Questions**: Open a discussion on GitHub
- **Bugs**: Open an issue with [BUG] prefix
- **Features**: Open an issue with [FEATURE] prefix
- **Security**: Email maintainer directly

## Recognition

Contributors will be:
- Listed in README.md
- Mentioned in release notes
- Credited in commits

## Code of Conduct

Be respectful, inclusive, and constructive. We're building for climate adaptation - let's keep it positive!

## License

By contributing, you agree that your contributions will be licensed under the Apache License 2.0.

---

**Thank you for helping make climate adaptation accessible to everyone!** 🌍💚
