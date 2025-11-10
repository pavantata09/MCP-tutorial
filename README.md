# MCP Server Tutorial - Python

A comprehensive guide to building Model Context Protocol (MCP) servers using Python.

## What is MCP?

The Model Context Protocol (MCP) is an open standard developed by Anthropic that enables AI applications, especially Large Language Models (LLMs), to securely connect with external data sources and tools. Think of it as a universal interface - like a USB-C port for AI - that allows seamless connections between AI models and your applications.

### Why MCP Matters

MCP solves the problem of LLMs being isolated from external data and tools. Instead of building custom integrations for every tool or data source, MCP provides:

- **Standardized Interface**: One protocol to connect AI with multiple tools and data sources
- **Secure Connections**: Built-in security for accessing external resources
- **Real-time Data Access**: Enable AI to fetch live data from APIs, databases, and files
- **Extended Capabilities**: Let AI perform actions like sending emails, querying databases, or executing code

## Prerequisites

Before you start, ensure you have:

- Python 3.9 or higher installed
- Basic understanding of Python programming
- pip package manager
- A text editor or IDE

## Installation

### 1. Set Up Your Environment

Create a virtual environment to isolate your dependencies:

```bash
python -m venv mcp-env
source mcp-env/bin/activate  # On Windows: mcp-env\Scripts\activate
```

### 2. Install Required Packages

Install the FastMCP library (simplified MCP server framework):

```bash
pip install mcp fastmcp
```

Or install with CLI tools:

```bash
pip install "mcp[cli]"
```

You may also need additional libraries depending on your use case:

```bash
pip install requests  # For HTTP calls
```

## Building Your First MCP Server

### Basic Server Structure

Create a file called `server.py`:

```python
from fastmcp import FastMCP

# Create a server instance with a descriptive name
mcp = FastMCP(name="My First MCP Server")

# Define a simple tool
@mcp.tool()
def add(a: int, b: int) -> int:
    """Adds two integer numbers together."""
    return a + b

# Make the server runnable
if __name__ == "__main__":
    mcp.run()
```

### Key Components Explained

1. **Server Instance**: `FastMCP(name="...")` creates your MCP server with a unique name
2. **Tools**: Functions decorated with `@mcp.tool()` that the AI can execute
3. **Type Hints**: Python type annotations automatically generate JSON schemas for inputs
4. **Docstrings**: Function docstrings become tool descriptions for the AI

### How FastMCP Works

FastMCP handles the complexity automatically:

- **Tool Name**: Uses the function name as the tool's identifier
- **Description**: Extracts the docstring as the tool description
- **Schema**: Generates JSON schema from type hints
- **Registration**: Makes tools available to AI models

## Project Structure

For more complex servers, use this organization:

```
my_mcp_server/
│
├── data/              # Sample data files
├── tools/             # MCP tool definitions
├── utils/             # Reusable utility functions
├── server.py          # Server instance
├── main.py            # Entry point
├── pyproject.toml     # Dependencies
└── README.md          # Documentation
```

### Modular Server Setup

**server.py** - Define the shared server instance:

```python
from mcp.server.fastmcp import FastMCP

# Shared MCP server instance
mcp = FastMCP("my_server")
```

**main.py** - Entry point to run the server:

```python
from server import mcp

if __name__ == "__main__":
    mcp.run()
```

## Creating Tools

Tools are the core functionality of your MCP server. Here are examples:

### Simple Calculation Tool

```python
@mcp.tool()
def multiply(a: float, b: float) -> float:
    """Multiplies two numbers together."""
    return a * b
```

### API Integration Tool

```python
import requests

@mcp.tool()
def get_weather(city: str) -> dict:
    """Fetches current weather data for a given city."""
    api_key = os.getenv("WEATHER_API_KEY")
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}"
    
    response = requests.get(url)
    return response.json()
```

### File Operation Tool

```python
@mcp.tool()
def read_file(filepath: str) -> str:
    """Reads and returns the content of a text file."""
    try:
        with open(filepath, 'r') as f:
            return f.read()
    except FileNotFoundError:
        return f"Error: File '{filepath}' not found"
```

## Resources in MCP

Resources expose static or dynamic data that models can access:

```python
@mcp.resource("config://settings")
def get_settings():
    """Provides configuration settings."""
    return {
        "version": "1.0",
        "features": ["tool1", "tool2"]
    }
```

## Integrating with Claude Desktop

### Configuration Steps

1. Open (or create) the Claude Desktop configuration file:

**macOS/Linux:**
```bash
code ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

**Windows:**
```bash
code %APPDATA%\Claude\claude_desktop_config.json
```

2. Add your server configuration:

```json
{
  "mcpServers": {
    "my_server": {
      "command": "uv",
      "args": [
        "--directory",
        "/ABSOLUTE/PATH/TO/your_project",
        "run",
        "main.py"
      ]
    }
  }
}
```

3. Replace `/ABSOLUTE/PATH/TO/your_project` with your actual project path

4. Restart Claude Desktop

5. Look for the tool icon (hammer) in the interface - your tools are now available!

## Running Your Server

### Local Development

Run the server directly:

```bash
python server.py
```

Or using the main entry point:

```bash
python main.py
```

### Testing Tools

Use the MCP CLI inspector to test your server:

```bash
mcp dev server.py
```

This opens an interactive interface to:
- List available tools
- Test tools with sample inputs
- Debug server responses

## Best Practices

1. **Clear Tool Names**: Use descriptive function names that indicate what the tool does
2. **Detailed Docstrings**: Write comprehensive descriptions for AI to understand tool purpose
3. **Type Hints**: Always include type annotations for proper schema generation
4. **Error Handling**: Implement try-catch blocks for robust tool execution
5. **Logging**: Add logging to track server operations and debug issues
6. **Security**: Never hardcode sensitive data; use environment variables
7. **Validation**: Validate inputs before processing to avoid errors

## Example: Complete Weather Server

Here's a complete example combining multiple concepts:

```python
import os
import logging
import requests
from fastmcp import FastMCP

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create server
mcp = FastMCP(name="Weather Server")

@mcp.tool()
def get_current_weather(city: str) -> dict:
    """Fetches current weather for the specified city."""
    logger.info(f"Fetching weather for {city}")
    
    api_key = os.getenv("WEATHER_API_KEY")
    if not api_key:
        return {"error": "API key not configured"}
    
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather"
        params = {"q": city, "appid": api_key, "units": "metric"}
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        data = response.json()
        return {
            "city": city,
            "temperature": data["main"]["temp"],
            "description": data["weather"][0]["description"],
            "humidity": data["main"]["humidity"]
        }
    except Exception as e:
        logger.error(f"Error fetching weather: {e}")
        return {"error": str(e)}

@mcp.tool()
def compare_weather(city1: str, city2: str) -> str:
    """Compares weather between two cities."""
    weather1 = get_current_weather(city1)
    weather2 = get_current_weather(city2)
    
    if "error" in weather1 or "error" in weather2:
        return "Unable to compare - error fetching weather data"
    
    temp_diff = abs(weather1["temperature"] - weather2["temperature"])
    
    return f"{city1}: {weather1['temperature']}°C, {city2}: {weather2['temperature']}°C. Difference: {temp_diff}°C"

if __name__ == "__main__":
    mcp.run()
```

## Common Use Cases

MCP servers are ideal for:

- **Database Queries**: Query SQLite, PostgreSQL, or other databases
- **API Integration**: Connect to external APIs (weather, stocks, news)
- **File Operations**: Read, write, and manage files
- **Email/SMS**: Send notifications or messages
- **Cloud Operations**: Deploy or manage cloud resources
- **Code Execution**: Run code snippets securely
- **Data Processing**: Analyze CSV, JSON, or other data formats

## Advanced Topics

### Asynchronous Tools

For I/O-bound operations, use async tools:

```python
import asyncio

@mcp.tool()
async def fetch_data_async(url: str) -> dict:
    """Asynchronously fetches data from a URL."""
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            return await response.json()
```

### Custom Return Types

Return complex data structures:

```python
from typing import List, Dict

@mcp.tool()
def analyze_data(numbers: List[float]) -> Dict[str, float]:
    """Analyzes a list of numbers and returns statistics."""
    return {
        "mean": sum(numbers) / len(numbers),
        "max": max(numbers),
        "min": min(numbers)
    }
```

### Error Handling Patterns

Implement robust error handling:

```python
@mcp.tool()
def safe_divide(a: float, b: float) -> dict:
    """Safely divides two numbers with error handling."""
    try:
        if b == 0:
            return {"error": "Division by zero"}
        return {"result": a / b}
    except Exception as e:
        return {"error": f"Unexpected error: {str(e)}"}
```

## Deployment

### Cloud Deployment Options

You can deploy MCP servers to various platforms:

- **DigitalOcean**: Using App Platform or Droplets
- **AWS**: EC2, Lambda, or ECS
- **Heroku**: Simple deployment with Git
- **Sevalla**: Modern PaaS with MCP templates

### Example: Basic HTTP Server

For production, wrap your MCP server in an HTTP endpoint:

```python
from fastapi import FastAPI
from fastmcp import FastMCP

app = FastAPI()
mcp = FastMCP("production_server")

@app.post("/mcp")
async def handle_mcp_request(request: dict):
    # Handle MCP protocol requests
    return mcp.handle_request(request)
```

## Troubleshooting

### Common Issues

**Server not appearing in Claude Desktop:**
- Check configuration file path is correct
- Verify absolute path to your project
- Ensure `uv` is in your system PATH
- Restart Claude Desktop after configuration changes

**Tools not executing:**
- Check error logs in your terminal
- Verify tool names and type hints
- Ensure all dependencies are installed
- Test tools using MCP CLI inspector

**Import errors:**
- Activate your virtual environment
- Reinstall packages: `pip install -r requirements.txt`
- Check Python version compatibility

## Resources

- [Official MCP Documentation](https://modelcontextprotocol.io)
- [FastMCP Documentation](https://gofastmcp.com)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [Awesome MCP Servers](https://github.com/punkpeye/awesome-mcp-servers)
- [Claude Desktop Integration Guide](https://docs.anthropic.com/claude/docs/mcp)

## Next Steps

Now that you understand the basics:

1. Build a custom server for your specific use case
2. Experiment with different tool types
3. Integrate with your favorite APIs
4. Share your server with the MCP community
5. Explore advanced features like prompts and resources

## Contributing

Feel free to contribute to this tutorial by:
- Adding more examples
- Improving documentation
- Sharing your own MCP servers
- Reporting issues or suggesting enhancements

## License

This tutorial is open source and available for learning purposes.

---

**Happy Building! 🚀**

For questions or feedback, feel free to open an issue or contribute to this repository.
