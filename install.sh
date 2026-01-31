#!/bin/bash

# AI-Powered Emotional Context Coach - Installation Script
# This script sets up the complete Django project with AI capabilities

set -e  # Exit on any error

echo "🚀 AI-Powered Emotional Context Coach Installation"
echo "=================================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging function
log() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1"
    exit 1
}

# Check if running on supported OS
check_os() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        OS="linux"
        log "Detected Linux system"
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        OS="macos"
        log "Detected macOS system"
    elif [[ "$OSTYPE" == "cygwin" ]] || [[ "$OSTYPE" == "msys" ]]; then
        OS="windows"
        log "Detected Windows system"
    else
        error "Unsupported operating system: $OSTYPE"
    fi
}

# Check Python installation
check_python() {
    log "Checking Python installation..."
    
    if command -v python3 &> /dev/null; then
        PYTHON_CMD="python3"
        PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
        log "Found Python $PYTHON_VERSION"
    elif command -v python &> /dev/null; then
        PYTHON_VERSION=$(python --version 2>&1 | cut -d' ' -f2)
        if [[ $PYTHON_VERSION == 3.* ]]; then
            PYTHON_CMD="python"
            log "Found Python $PYTHON_VERSION"
        else
            error "Python 3.8+ is required, found Python $PYTHON_VERSION"
        fi
    else
        error "Python is not installed. Please install Python 3.8+ first."
    fi
    
    # Check Python version
    PYTHON_VERSION_MAJOR=$(echo $PYTHON_VERSION | cut -d'.' -f1)
    PYTHON_VERSION_MINOR=$(echo $PYTHON_VERSION | cut -d'.' -f2)
    
    if [[ $PYTHON_VERSION_MAJOR -lt 3 ]] || [[ $PYTHON_VERSION_MAJOR -eq 3 && $PYTHON_VERSION_MINOR -lt 8 ]]; then
        error "Python 3.8+ is required, found Python $PYTHON_VERSION"
    fi
}

# Check pip installation
check_pip() {
    log "Checking pip installation..."
    
    if command -v pip3 &> /dev/null; then
        PIP_CMD="pip3"
    elif command -v pip &> /dev/null; then
        PIP_CMD="pip"
    else
        error "pip is not installed. Please install pip first."
    fi
    
    log "Found pip"
}

# Install Redis
install_redis() {
    log "Checking Redis installation..."
    
    if command -v redis-server &> /dev/null; then
        log "Redis is already installed"
        return 0
    fi
    
    log "Installing Redis..."
    
    case $OS in
        "linux")
            if command -v apt-get &> /dev/null; then
                sudo apt-get update
                sudo apt-get install -y redis-server
            elif command -v yum &> /dev/null; then
                sudo yum install -y redis
            elif command -v pacman &> /dev/null; then
                sudo pacman -S redis
            else
                warn "Could not auto-install Redis. Please install manually."
                return 1
            fi
            ;;
        "macos")
            if command -v brew &> /dev/null; then
                brew install redis
            else
                warn "Homebrew not found. Please install Redis manually: https://redis.io/download"
                return 1
            fi
            ;;
        "windows")
            warn "Please install Redis for Windows manually: https://github.com/microsoftarchive/redis/releases"
            return 1
            ;;
    esac
    
    log "Redis installed successfully"
}

# Create virtual environment
create_venv() {
    log "Creating virtual environment..."
    
    if [[ -d "venv" ]]; then
        warn "Virtual environment already exists. Removing old one..."
        rm -rf venv
    fi
    
    $PYTHON_CMD -m venv venv
    
    # Activate virtual environment
    case $OS in
        "windows")
            source venv/Scripts/activate
            ;;
        *)
            source venv/bin/activate
            ;;
    esac
    
    log "Virtual environment created and activated"
}

# Install Python packages
install_packages() {
    log "Installing Python packages..."
    
    # Upgrade pip first
    pip install --upgrade pip
    
    # Install packages
    pip install -r requirements.txt
    
    log "Python packages installed successfully"
}

# Create Django project structure
create_project_structure() {
    log "Creating Django project structure..."
    
    # Create main directories
    mkdir -p ai_models
    mkdir -p coach/templates/coach
    mkdir -p coach/static/coach/css
    mkdir -p coach/static/coach/js
    mkdir -p emotional_coach_ai
    mkdir -p static
    mkdir -p media
    
    log "Project structure created"
}

# Initialize database
setup_database() {
    log "Setting up database..."
    
    # Create migrations
    $PYTHON_CMD manage.py makemigrations coach
    
    # Apply migrations
    $PYTHON_CMD manage.py migrate
    
    log "Database setup complete"
}

# Create superuser
create_superuser() {
    log "Creating superuser account..."
    echo ""
    echo "Please create a superuser account for admin access:"
    $PYTHON_CMD manage.py createsuperuser
}

# Load initial data
load_initial_data() {
    log "Loading initial data..."
    
    # Create initial communication goals
    $PYTHON_CMD manage.py shell << EOF
from coach.models import CommunicationGoal

goals = [
    {'name': 'negotiate', 'description': 'Find win-win solutions and reach agreements', 'icon': 'fas fa-handshake'},
    {'name': 'comfort', 'description': 'Provide emotional support and understanding', 'icon': 'fas fa-heart'},
    {'name': 'instruct', 'description': 'Give clear directions and guidance', 'icon': 'fas fa-chalkboard-teacher'},
    {'name': 'motivate', 'description': 'Inspire and encourage action', 'icon': 'fas fa-rocket'},
    {'name': 'apologize', 'description': 'Express regret and make amends', 'icon': 'fas fa-hands-helping'},
    {'name': 'request', 'description': 'Ask for help or resources politely', 'icon': 'fas fa-hand-paper'},
    {'name': 'feedback', 'description': 'Provide constructive criticism', 'icon': 'fas fa-comment-dots'},
]

for goal_data in goals:
    goal, created = CommunicationGoal.objects.get_or_create(
        name=goal_data['name'],
        defaults={
            'description': goal_data['description'],
            'icon': goal_data['icon'],
            'is_active': True
        }
    )
    if created:
        print(f"Created goal: {goal.get_name_display()}")
    else:
        print(f"Goal already exists: {goal.get_name_display()}")
EOF
    
    log "Initial data loaded"
}

# Start Redis server
start_redis() {
    log "Starting Redis server..."
    
    # Check if Redis is already running
    if pgrep redis-server > /dev/null; then
        log "Redis server is already running"
        return 0
    fi
    
    # Start Redis in background
    case $OS in
        "linux"|"macos")
            nohup redis-server > /dev/null 2>&1 &
            ;;
        "windows")
            # On Windows, user needs to start Redis manually
            warn "Please start Redis server manually"
            return 1
            ;;
    esac
    
    # Wait a moment for Redis to start
    sleep 2
    
    # Verify Redis is running
    if pgrep redis-server > /dev/null; then
        log "Redis server started successfully"
    else
        warn "Redis server may not have started properly"
    fi
}

# Create .env file
create_env_file() {
    if [[ ! -f ".env" ]]; then
        log "Creating .env file..."
        cp .env.example .env
        
        # Generate a random secret key
        SECRET_KEY=$(python3 -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')
        
        # Update .env file with generated secret key
        if [[ "$OS" == "macos" ]]; then
            sed -i '' "s/your-secret-key-here/$SECRET_KEY/" .env
        else
            sed -i "s/your-secret-key-here/$SECRET_KEY/" .env
        fi
        
        log ".env file created with random secret key"
    else
        log ".env file already exists"
    fi
}

# Initialize Git repository
init_git() {
    if [[ ! -d ".git" ]]; then
        log "Initializing Git repository..."
        git init
        git add .
        git commit -m "Initial commit: AI Emotional Context Coach Django project"
        log "Git repository initialized"
    else
        log "Git repository already exists"
    fi
}

# Run tests
run_tests() {
    log "Running tests..."
    $PYTHON_CMD manage.py test coach --verbosity=2
    log "Tests completed"
}

# Collect static files
collect_static() {
    log "Collecting static files..."
    $PYTHON_CMD manage.py collectstatic --noinput
    log "Static files collected"
}

# Main installation function
main() {
    echo -e "${BLUE}"
    cat << "EOF"
    ___    ____   ______                 __  _                   __   ______                 __  
   /   |  /  _/  / ____/___  ____  _____/ /_(_)___  ____  ____ _/ /  / ____/___  ____ ______/ /_ 
  / /| |  / /   / __/ / __ \/ __ \/ ___/ __/ / __ \/ __ \/ __ `/ /  / /   / __ \/ __ `/ ___/ __ \
 / ___ |_/ /   / /___/ / / / /_/ / /__/ /_/ / /_/ / / / / /_/ / /  / /___/ /_/ / /_/ / /__/ / / /
/_/  |_/___/  /_____/_/ /_/\____/\___/\__/_/\____/_/ /_/\__,_/_/   \____/\____/\__,_/\___/_/ /_/ 
                                                                                                  
EOF
    echo -e "${NC}"
    
    # Run installation steps
    check_os
    check_python
    check_pip
    install_redis
    create_venv
    install_packages
    create_project_structure
    create_env_file
    setup_database
    load_initial_data
    create_superuser
    start_redis
    collect_static
    init_git
    
    # Run tests (optional)
    echo ""
    read -p "Run tests? [y/N]: " run_test
    if [[ $run_test =~ ^[Yy]$ ]]; then
        run_tests
    fi
    
    echo ""
    echo -e "${GREEN}🎉 Installation completed successfully!${NC}"
    echo ""
    echo -e "${BLUE}Next steps:${NC}"
    echo "1. Activate virtual environment:"
    case $OS in
        "windows")
            echo "   source venv/Scripts/activate"
            ;;
        *)
            echo "   source venv/bin/activate"
            ;;
    esac
    echo "2. Start the development server:"
    echo "   python manage.py runserver"
    echo "3. Visit http://127.0.0.1:8000/ to see your app"
    echo "4. Access admin panel at http://127.0.0.1:8000/admin/"
    echo ""
    echo -e "${YELLOW}Important notes:${NC}"
    echo "• Make sure Redis server is running before starting Django"
    echo "• Your admin credentials are needed to access the admin panel"
    echo "• Check README.md for detailed documentation"
    echo "• The .env file contains your secret keys - keep it secure!"
    echo ""
    echo -e "${GREEN}Happy coding! 🚀${NC}"
}

# Check if script is being sourced or executed
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi
