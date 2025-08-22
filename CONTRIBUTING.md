# Contributing to Cogni

Thank you for your interest in contributing to Cogni! This guide will help you get started with contributing to our AI-native semantic content management system.

## 🚀 Getting Started

### Prerequisites
- Python 3.9 or higher
- Git
- Basic understanding of FastAPI, async/await, and semantic data concepts

### Development Setup

1. **Fork and Clone**
   ```bash
   git clone https://github.com/your-username/cogni.git
   cd cogni
   ```

2. **Set up Development Environment**
   ```bash
   # Create virtual environment
   python -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   
   # Install development dependencies
   make install-dev
   ```

3. **Verify Setup**
   ```bash
   # Run tests
   make test
   
   # Start development server
   make dev
   
   # Format code
   make format
   ```

## 🎯 How to Contribute

### Types of Contributions We Welcome

- **🐛 Bug Reports**: Help us identify and fix issues
- **✨ Feature Requests**: Propose new functionality
- **📚 Documentation**: Improve guides, examples, and API docs
- **🧪 Tests**: Expand test coverage for better reliability
- **🔧 Code Improvements**: Refactoring, performance, and quality enhancements
- **🤖 AI Integrations**: New MCP capabilities and semantic features

### Development Process

1. **Create an Issue**
   - For bugs: Describe the problem, steps to reproduce, and expected behavior
   - For features: Explain the use case and proposed solution
   - Check existing issues to avoid duplicates

2. **Fork and Branch**
   ```bash
   git checkout -b feature/your-feature-name
   # or
   git checkout -b bugfix/issue-number
   ```

3. **Make Changes**
   - Follow our coding standards (enforced by black, isort, and ruff)
   - Add tests for new functionality
   - Update documentation as needed
   - Ensure semantic intelligence is preserved

4. **Test Your Changes**
   ```bash
   make test          # Run test suite
   make format        # Format code
   make lint          # Check code quality
   make type-check    # Verify types
   ```

5. **Commit and Push**
   ```bash
   git add .
   git commit -m "feat: add semantic field validation for temporal data"
   git push origin feature/your-feature-name
   ```

6. **Create Pull Request**
   - Use our PR template
   - Link related issues
   - Describe changes and testing performed

## 📋 Coding Standards

### Code Style
- **Formatting**: Automated with `black` and `isort`
- **Linting**: Enforced with `ruff` 
- **Type Hints**: Required for all public APIs
- **Docstrings**: Use Google-style docstrings

### Architecture Principles
- **Semantic-First**: All data should be self-describing
- **AI-Native**: Design for intelligent automation
- **Privacy-Aware**: Respect field-level privacy controls
- **Policy-Driven**: Governance should be configurable
- **Async-First**: Use async/await for I/O operations

### Example Code Structure
```python
"""Module docstring describing purpose."""

from typing import Dict, List, Optional
from datetime import datetime

from cogni.models import SemanticField
from cogni.policy import PolicyDecision

class ExampleComponent:
    """Class implementing semantic intelligence."""
    
    def __init__(self, repository: SemanticRepository):
        """Initialize component with semantic repository."""
        self.repository = repository
    
    async def process_semantic_data(
        self, 
        data: Dict[str, Any], 
        context: Optional[str] = None
    ) -> PolicyDecision:
        """Process data with semantic awareness.
        
        Args:
            data: Input data to process
            context: Optional context for policy decisions
            
        Returns:
            Policy decision with confidence score
            
        Raises:
            ValidationError: If data doesn't meet semantic requirements
        """
        # Implementation
        pass
```

## 🧪 Testing Guidelines

### Test Structure
```
tests/
├── unit/           # Unit tests for individual components  
├── integration/    # Integration tests for workflows
└── performance/    # Performance and load tests
```

### Test Requirements
- **Coverage**: Aim for 90%+ test coverage
- **Semantic Tests**: Verify metadata and privacy handling
- **Policy Tests**: Test governance and validation logic
- **AI Tests**: Validate MCP interface behavior
- **Error Cases**: Test failure modes and edge cases

### Example Test
```python
import pytest
from cogni import SemanticRepository, SemanticField

@pytest.mark.asyncio
async def test_semantic_field_privacy_enforcement():
    """Test that sensitive fields are properly protected."""
    repo = SemanticRepository("./test_data")
    
    # Create field with sensitive privacy level
    sensitive_field = SemanticField(
        name="email",
        semantic_type="contact_information", 
        privacy_level="sensitive",
        # ... other attributes
    )
    
    # Test that access is properly controlled
    # ... test implementation
```

## 🤖 Semantic Intelligence Guidelines

When contributing to Cogni's semantic features:

### Semantic Types
- Use descriptive, standardized semantic types
- Document privacy implications
- Consider AI agent interpretation

### Policy Logic  
- Design policies to be explainable
- Provide confidence scores
- Include suggested alternatives for denials

### MCP Capabilities
- Follow MCP protocol standards
- Ensure capabilities are discoverable
- Include comprehensive parameter documentation

## 📚 Documentation

### What to Document
- **API Changes**: Update docstrings and endpoint docs
- **New Features**: Add examples to README and guides
- **Breaking Changes**: Highlight in CHANGELOG
- **Semantic Models**: Document field meanings and relationships

### Documentation Style
- Use clear, concise language
- Include code examples
- Explain the "why" not just the "what"
- Consider AI agent consumption

## 🐛 Reporting Issues

### Bug Reports Should Include
- **Description**: Clear summary of the issue
- **Environment**: Python version, OS, dependencies
- **Reproduction**: Step-by-step instructions
- **Expected vs Actual**: What should happen vs what does happen
- **Semantic Context**: Which content models or fields are involved

### Feature Requests Should Include
- **Use Case**: Why is this needed?
- **Proposed Solution**: How should it work?
- **Semantic Implications**: How does it fit with semantic intelligence?
- **AI Integration**: How would AI agents use this feature?

## 🔄 Release Process

### Semantic Versioning
- **MAJOR**: Breaking API changes
- **MINOR**: New features, backward compatible
- **PATCH**: Bug fixes, backward compatible

### What We Track
- Semantic model evolution
- Policy engine improvements
- MCP capability additions
- Performance enhancements

## 💬 Community

- **Discussions**: Use GitHub Discussions for questions
- **Issues**: Use GitHub Issues for bugs and feature requests  
- **Code Review**: All contributions require review
- **Mentoring**: We help new contributors learn semantic concepts

## ⭐ Recognition

Contributors are recognized in:
- GitHub contributors list
- CHANGELOG.md for significant contributions
- Documentation credits
- Release notes

---

Thank you for helping make Cogni the best AI-native content management system! 🚀

For questions about contributing, please open a GitHub Discussion or reach out to the maintainers.