# Contributing to Tala Services

First off, thank you for considering contributing to this project! Your contributions help us build better services for our users.

This project follows [Tala Code Review Guidelines](https://talamobile.atlassian.net/wiki/spaces/ATLAS/pages/1096583374/Code+Review+Pull+Request+Guidelines).

## Table of Contents
- [Development Workflow](#development-workflow)
- [Testing Responsibilities](#testing-responsibilities)
- [Pre-commit Hooks](#pre-commit-hooks)
- [Code Style](#code-style)
- [Submitting a Pull Request](#submitting-a-pull-request)
- [Git Guidelines](#git-guidelines)
- [Service-Specific Guidelines](#service-specific-guidelines)

## Development Workflow

1. **Before Starting Development**
   - Review the JIRA ticket thoroughly
   - Clarify any assumptions with the Project Manager or Product Owner
   - Understand the requirements and acceptance criteria

2. **During Development**
   - Engineer completes the code implementation
   - Add or update unit tests to cover the changes
   - Conduct local verification testing
   - Update documentation as needed

3. **Pull Request Process**
   - Open a Pull Request with your changes
   - Reach out to the [Maintainers](../README.md#maintainers) if help is needed (via Slack or Draft PR)
   - Service Maintainers will review your PR within 1 business day
   - Address feedback from reviewers
   - Ensure all tests pass in the CI pipeline
   - Once approved, merge your code

## Testing Responsibilities

### Unit Testing
- All new code must have corresponding unit tests
- Aim for high code coverage (as specified by your team's standards)
- Run the unit tests locally before submitting a PR

### Integration Testing
- Add or update integration tests for your changes where applicable
- Verify functionality across service boundaries

### Manual Testing
- Perform manual verification for complex features
- Document any test cases or scenarios that were manually verified
- Instructions for manual testing should be available in the service's [BUILDING.md](BUILDING.md)

## Pre-commit Hooks

This project uses pre-commit hooks to ensure code quality and consistency before commits are made. This helps catch issues early in the development process.

### Setup Instructions

1. **Install pre-commit**:
   ```bash
   pip install pre-commit
   ```

2. **Install the git hooks**:
   ```bash
   pre-commit install
   ```

3. **Run against all files** (optional, but recommended when first setting up):
   ```bash
   pre-commit run --all-files
   ```

### Available Hooks

The project includes the following pre-commit hooks:

- **Black**: Code formatting for Python
- **isort**: Import sorting for Python
- **flake8**: Linting for Python
- **mypy**: Static type checking for Python
- **trailing-whitespace**: Removes trailing whitespace
- **end-of-file-fixer**: Ensures files end with a newline

### Bypassing Hooks

In rare cases when you need to bypass the pre-commit hooks (not recommended):

```bash
git commit -m "Your message" --no-verify
```

## Code Style

### General Guidelines
- Follow the language-specific style guide for your project:
  - [Python Style Guide](https://talamobile.atlassian.net/wiki/spaces/ATLAS/pages/2846228677/Python+Style+Guide)

### IDE Configuration
- Configure your IDE according to the project's style requirements
- IDE-specific configuration files may be available in the project repository

## Submitting a Pull Request

### Before Submission
- All tests must pass locally (unit, integration, etc.)
- Code should be well-documented and follow the project style guide
- Ensure your branch is rebased on the latest version of the target branch

### PR Content
- Provide a clear description of the changes
- Link to the relevant JIRA ticket
- Include screenshots of UI changes or manual test results if applicable
- Add notes about any database migrations or special deployment instructions
- Complete the PR template if one exists

### Review Process
- Respond to reviewer feedback promptly
- Make requested changes and push updates to your branch
- Once approved, merge your PR following the project's merge strategy

## Git Guidelines

### Branching Strategy
- Follow the [Tala Git Flow for Atlas and Common Libraries](https://talamobile.atlassian.net/wiki/spaces/ATLAS/pages/2764898308/Git+Best+Practice+Rebasing+instead+of+Merging)
- Use feature branches based on the target branch (typically `develop`)
- Name branches following the convention: `feature/JIRA-123-short-description` or `bugfix/JIRA-456-issue-description`

### Commit Messages
- Follow [Commit Message Guidelines](https://chris.beams.io/posts/git-commit/)
- Each commit should be a logical unit of change
- Include the JIRA ticket number in the commit message when applicable

### Rebasing vs. Merging
- Use `git rebase` instead of `git merge` to update your feature branch
- Keep the Git history linear by placing your commits on top of the current `HEAD` of the target branch
- Example rebasing workflow:
  ```bash
  # Update your local copy of the target branch (usually develop)
  git checkout develop
  git pull
  
  # Rebase your feature branch on top of the updated target branch
  git checkout feature/your-branch
  git rebase develop
  
  # Force push your updated branch if it's already been pushed to remote
  git push --force-with-lease
  ```

### Cleaning Up Commit History
As a **last resort** to clean up commit history:
```bash
# Create a backup of your branch first
git branch backup/feature-branch feature-branch

# Fetch latest develop
git checkout develop && git pull

# Generate a diff file
git diff develop..feature-branch > patch.diff

# Reset your feature branch from develop
git checkout -B feature-branch develop

# Apply the patch
git apply patch.diff && rm patch.diff

# Re-commit your change
git commit -am "Your complete commit message"

# Force push (verify changes first!)
git push -fu origin HEAD
```

## Service-Specific Guidelines
Each service may have specific guidelines or requirements for contributions. Please refer to the service's documentation for any additional rules or practices that should be followed.

This contribution guide aims to provide a clear process for contributing to this project. If you have any questions or need further clarification, please reach out to the [Maintainers](../README.md#maintainers) listed in the README.
