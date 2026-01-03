#!/bin/bash

# Development helper script for beangulp-taioan

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

echo_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

echo_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if virtual environment exists
check_venv() {
    if [ ! -d ".venv" ]; then
        echo_warn "Virtual environment not found."
        read -p "Create it now? (y/n) " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            python -m venv .venv
            echo_info "Virtual environment created."
            echo_info "Activate with: source .venv/bin/activate"
        else
            echo_error "Virtual environment required. Exiting."
            exit 1
        fi
    fi
}

# Install dependencies
install_deps() {
    echo_info "Installing dependencies..."
    pip install -e ".[dev]"
    pip install -r requirements-dev.txt
    echo_info "Dependencies installed."
}

# Run tests
run_tests() {
    echo_info "Running tests..."
    pytest -v
}

# Format code
format_code() {
    echo_info "Formatting code..."
    black src/ tests/ examples/
    ruff check --fix src/ tests/
    echo_info "Code formatted."
}

# Lint code
lint_code() {
    echo_info "Linting code..."
    ruff check src/ tests/
    mypy src/
}

# Quick dev cycle: format, lint, test
quick_check() {
    echo_info "Running quick check (format + lint + test)..."
    format_code
    lint_code
    run_tests
    echo_info "All checks passed!"
}

# Main script
case "${1:-help}" in
    setup)
        check_venv
        install_deps
        ;;
    test)
        run_tests
        ;;
    format)
        format_code
        ;;
    lint)
        lint_code
        ;;
    check)
        quick_check
        ;;
    *)
        echo "Usage: $0 {setup|test|format|lint|check}"
        echo ""
        echo "Commands:"
        echo "  setup   - Set up development environment"
        echo "  test    - Run tests"
        echo "  format  - Format code"
        echo "  lint    - Lint code"
        echo "  check   - Format, lint, and test (quick dev cycle)"
        exit 1
        ;;
esac
