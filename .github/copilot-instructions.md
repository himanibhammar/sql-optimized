<!-- Use this file to provide workspace-specific custom instructions to Copilot. For more details, visit https://code.visualstudio.com/docs/copilot/copilot-customization#_use-a-githubcopilotinstructionsmd-file -->

# SQL Query Optimizer Project - Copilot Instructions

This is a full-stack web application for natural language to SQL query conversion and optimization using Flask backend and React frontend with local Ollama LLMs.

## Project Structure

### Backend (Python/Flask)
- **Flask API server** with RESTful endpoints
- **Database connectors** for MySQL, PostgreSQL, SQLite
- **Ollama LLM integration** for query generation and optimization
- **Query analysis and performance utilities**
- **Modular architecture** with separate routes, models, and utilities

### Frontend (React.js)
- **Material-UI components** for modern UI
- **Multi-step workflow** for database connection, query generation, optimization
- **Real-time API communication** with axios
- **Syntax highlighting** for SQL queries
- **Performance visualization** and comparison tools

## Key Technologies
- **Backend**: Flask, SQLAlchemy, Ollama, pandas
- **Frontend**: React, Material-UI, Chart.js, react-syntax-highlighter
- **LLM Models**: Code Llama (query generation), Wizard Coder (optimization)
- **Databases**: MySQL, PostgreSQL, SQLite support

## Development Guidelines
- Follow RESTful API design patterns
- Use Material-UI components for consistent styling
- Implement proper error handling and loading states
- Use TypeScript-style prop validation for React components
- Follow Flask blueprint organization for backend routes
- Implement comprehensive logging for debugging
- Use environment variables for configuration

## Code Style
- **Python**: Follow PEP 8 style guidelines
- **JavaScript/React**: Use ES6+ features and functional components
- **SQL**: Use uppercase keywords and proper formatting
- **API**: Use clear, descriptive endpoint names and HTTP methods

## Security Considerations
- Validate all database inputs to prevent SQL injection
- Use parameterized queries for database operations
- Implement rate limiting for API endpoints
- Sanitize user inputs before LLM processing
- Use environment variables for sensitive configuration
