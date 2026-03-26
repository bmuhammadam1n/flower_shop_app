# Contributing to Flower Shop 🌸

Thank you for your interest in contributing! This document will help you get started.

## 🐛 Reporting Bugs

Before creating a bug report:
- [ ] Check if the issue already exists in [Issues](https://github.com/YOUR_USERNAME/flower-shop/issues)
- [ ] Test on the latest version
- [ ] Gather information (error messages, screenshots, steps to reproduce)

### How to Submit a Bug Report

1. Click **New Issue**
2. Select **🐛 Bug Report**
3. Fill out the template completely
4. Submit!

## 💡 Suggesting Features

Before suggesting a feature:
- [ ] Check if it's already suggested in [Issues](https://github.com/YOUR_USERNAME/flower-shop/issues)
- [ ] Ensure it aligns with project goals

### How to Submit a Feature Request

1. Click **New Issue**
2. Select **💡 Feature Request**
3. Fill out the template
4. Submit!

## 🏷️ Issue Labels

We use labels to categorize issues:

### Priority
- 🔴 `priority: critical` - Must fix immediately
- 🟠 `priority: high` - Should fix soon
- 🟡 `priority: medium` - Normal priority
- 🟢 `priority: low` - Nice to have

### Status
- `status: needs-triage` - Needs investigation
- `status: confirmed` - Confirmed bug/feature
- `status: in-progress` - Being worked on
- `status: blocked` - Waiting on something
- `status: ready-for-review` - Ready for review

### Modules
- `module: models` - Database models
- `module: views` - View functions
- `module: templates` - HTML templates
- `module: admin` - Admin panel
- `module: css` - Styling

## 🔀 Pull Requests

### Before Submitting a PR
- [ ] Code follows project style
- [ ] Self-review completed
- [ ] Tests added/updated (if applicable)
- [ ] Documentation updated
- [ ] No console errors

### PR Process
1. Fork the repository
2. Create a branch: `git checkout -b feature/your-feature-name`
3. Make your changes
4. Commit: `git commit -m "Add: your feature"`
5. Push: `git push origin feature/your-feature-name`
6. Open a Pull Request

### PR Template
Please include:
- Description of changes
- Related issue number (e.g., "Closes #123")
- Screenshots (if UI changes)
- Testing done

## 💻 Development Setup

```bash
# Fork and clone
git clone https://github.com/bmuhammadam1n/flower-shop_app.git
cd flower-shop

# Virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run server
python manage.py runserver


📝 Code Style

    Follow PEP 8 for Python
    Use meaningful variable names
    Add comments for complex logic
    Keep functions small and focused


🙏 Thank You!
Your contributions make this project better for everyone! 🌸
