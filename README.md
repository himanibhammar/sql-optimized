# SQL Query Optimizer Web Application

A comprehensive web application for natural language to SQL query conversion and optimization using Flask backend and React frontend with local Ollama LLMs.

## Features

### Phase 1: Database Connection & Query Generation
- Connect to multiple database types (MySQL, PostgreSQL, SQLite)
- Natural language query input
- Database schema visualization
- AI-powered SQL query generation using Ollama LLMs

### Phase 2: Query Optimization & Comparison
- Multiple query suggestions with optimization analysis
- Performance comparison (cost, speed, execution time)
- AI-powered query optimization
- Query execution and results display

## Technology Stack

### Backend
- **Flask**: Python web framework
- **SQLAlchemy**: Database ORM
- **Ollama**: Local LLM integration
- **Database Connectors**: MySQL, PostgreSQL, SQLite

### Frontend
- **React.js**: Frontend framework
- **Axios**: HTTP client
- **Material-UI**: UI components
- **Chart.js**: Data visualization

## LLM Models

1. **Code Llama (7B)**: Primary model for natural language to SQL conversion
2. **Wizard Coder (7B)**: Secondary model for SQL query optimization

## Project Structure

```
├── backend/
│   ├── app.py                 # Flask application entry point
│   ├── models/
│   │   ├── database.py        # Database connection models
│   │   └── llm.py            # LLM integration
│   ├── routes/
│   │   ├── database.py        # Database connection routes
│   │   ├── query.py          # Query generation routes
│   │   └── optimization.py   # Query optimization routes
│   └── utils/
│       ├── query_analyzer.py  # Query analysis utilities
│       └── performance.py     # Performance metrics
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/        # React components
│   │   ├── services/          # API services
│   │   └── utils/            # Utility functions
│   └── package.json
├── requirements.txt
└── README.md
```

## Installation

### Prerequisites
- Python 3.8+
- Node.js 16+
- Ollama installed locally

### Backend Setup
1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

3. Run Flask server:
```bash
python backend/app.py
```

### Frontend Setup
1. Install Node dependencies:
```bash
cd frontend
npm install
```

2. Start React development server:
```bash
npm start
```

### Ollama Setup
1. Install Ollama models:
```bash
ollama pull codellama:7b
ollama pull wizardcoder:7b
```

## Usage

1. **Connect Database**: Choose database type and provide connection details
2. **View Schema**: Explore database tables and structure
3. **Ask Question**: Input natural language query
4. **Review Options**: Compare generated SQL queries
5. **Optimize**: Select and optimize queries for better performance
6. **Execute**: Run optimized query and view results

## API Endpoints

- `POST /api/database/connect` - Connect to database
- `GET /api/database/schema` - Get database schema
- `POST /api/query/generate` - Generate SQL from natural language
- `POST /api/query/optimize` - Optimize SQL query
- `POST /api/query/execute` - Execute SQL query
- `GET /api/query/compare` - Compare query performance

## Contributing

1. Fork the repository
2. Create feature branch
3. Commit changes
4. Push to branch
5. Create Pull Request

## License

MIT License
