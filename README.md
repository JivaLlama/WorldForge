# WorldForge

A plugin-based desktop application for worldbuilders, writers, RPG game masters, and creators to design, manage, and visualize fictional worlds.

## Features

- **Plugin Architecture**: Extensible plugin system for custom functionality
- **Event-Driven Design**: Robust communication between components via event bus
- **Database-Agnostic**: Flexible data engine supporting multiple backends
- **Schema Validation**: YAML-based schema definitions with automatic validation
- **Interactive Maps**: Image-based maps with pins, grids, and scales
- **Character Management**: RPG character templates and management
- **Offline-First**: Local data storage with YAML/Markdown persistence

## Architecture

WorldForge uses a modern plugin-based architecture with three core components:

### Core Infrastructure
- **DataEngine**: Database abstraction layer with schema validation
- **EventBus**: Event-driven communication system with pattern matching
- **ModuleRegistry**: Plugin discovery, loading, and lifecycle management

### Plugin System
- **PluginInterface**: Abstract base class for all plugins
- **SchemaContract**: YAML-based data validation system
- **UIAdapter**: Framework abstraction for different UI systems

## Installation

### Option 1: Conda Environment (Recommended)

1. Clone this repository
2. Create and activate conda environment:
   ```bash
   # Using the setup script (recommended)
   ./setup_conda_env.sh
   
   # Or manually
   conda env create -f environment.yml
   conda activate worldforge
   ```
3. Run the application:
   ```bash
   ./run_worldforge.sh
   ```

### Option 2: pip Installation

1. Clone this repository
2. Install dependencies:
   ```bash
   pip3 install -r requirements.txt
   ```
3. Run the application:
   ```bash
   # Option 1: Use the launch script (recommended)
   ./run_worldforge.sh
   
   # Option 2: Run directly
   python3 src/main_frontend.py
   ```

## Quick Start

1. Launch WorldForge:
   ```bash
   ./run_worldforge.sh
   ```

2. Create a new world using File > New World
3. Load or create a world to enable modules
4. Launch modules from the Modules menu:
   - Character Manager
   - Map Manager
   - Location Manager
5. Use the Plugin Manager to view loaded plugins

## Plugin Development

### Creating a Plugin

1. Create a new file in `src/plugins/your_plugin.py`
2. Implement the `PluginInterface`:

```python
from core.plugin_interface import PluginInterface

class YourPlugin(PluginInterface):
    name = "Your Plugin"
    version = "1.0.0"
    dependencies = []
    priority = 100
    
    def initialize(self, data_engine, event_bus):
        # Plugin initialization
        pass
    
    def shutdown(self):
        # Plugin cleanup
        pass
```

3. Register your plugin in `plugin_config.yaml`
4. Define schemas in `schema.yaml` if needed

### Plugin Features

- **Event Handling**: Subscribe to and publish events
- **Data Access**: Use DataEngine for database operations
- **Schema Validation**: Define and validate data structures
- **UI Integration**: Create DearPyGUI interfaces
- **Hot Reloading**: Development-time plugin reloading

## Testing

Run the test suite to verify functionality:
```bash
# Test core infrastructure
python3 test_core_verification.py

# Test with timeouts (prevents hangs)
python3 test_with_timeout.py
```

## Project Structure

```
WorldForge/
├── src/
│   ├── main_frontend.py        # Main application entry point
│   ├── core/                   # Core infrastructure
│   │   ├── data_engine.py      # Database abstraction
│   │   ├── event_bus.py        # Event system
│   │   ├── module_registry.py # Plugin management
│   │   └── schema_contract.py  # Data validation
│   ├── plugins/                # Plugin implementations
│   ├── ui/                     # UI framework adapters
│   └── archive/                # Legacy code
├── templates/                  # Default templates
├── schema.yaml                 # Data schemas
├── plugin_config.yaml          # Plugin configuration
└── run_worldforge.sh          # Launch script
```

## Development

### Environment Management

#### Conda Environment Commands

```bash
# Activate environment
conda activate worldforge

# Deactivate environment
conda deactivate

# Update environment
conda env update -f environment.yml

# Remove environment
conda env remove -n worldforge

# List environments
conda env list
```

#### Development Dependencies

The conda environment includes:
- **Core dependencies**: dearpygui, pyyaml, pillow, markdown-it-py
- **Development tools**: bump2version for version management
- **Optional tools**: pytest, black, flake8 (commented in requirements-conda.txt)

### Core Infrastructure

The application is built on three robust core components:

1. **DataEngine**: Provides database abstraction with schema validation
2. **EventBus**: Enables event-driven communication between components
3. **ModuleRegistry**: Manages plugin lifecycle and dependencies

### Adding New Features

1. **New Plugins**: Create in `src/plugins/` and implement `PluginInterface`
2. **New Schemas**: Add to `schema.yaml` for data validation
3. **New UI Components**: Extend `UIAdapter` for different frameworks
4. **New Events**: Define in `event_bus.py` and use throughout the system

### Contributing

1. Fork the repository
2. Create a feature branch
3. Implement your changes
4. Add tests for new functionality
5. Submit a pull request

## License

MIT License
