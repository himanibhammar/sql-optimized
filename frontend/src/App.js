import React, { useState } from 'react';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import { Container, Box, Typography, AppBar, Toolbar } from '@mui/material';
import DatabaseConnection from './components/DatabaseConnection';
import SchemaViewer from './components/SchemaViewer';
import QueryGenerator from './components/QueryGenerator';
import QueryOptimizer from './components/QueryOptimizer';
import QueryComparison from './components/QueryComparison';
import QueryExecutor from './components/QueryExecutor';

const theme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: '#1976d2',
    },
    secondary: {
      main: '#dc004e',
    },
    background: {
      default: '#f5f5f5',
    },
  },
  typography: {
    fontFamily: '"Roboto", "Helvetica", "Arial", sans-serif',
    h4: {
      fontWeight: 600,
    },
    h6: {
      fontWeight: 500,
    },
  },
  components: {
    MuiPaper: {
      styleOverrides: {
        root: {
          boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
          borderRadius: '12px',
        },
      },
    },
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: '8px',
          textTransform: 'none',
          fontWeight: 500,
        },
      },
    },
  },
});

function App() {
  const [currentStep, setCurrentStep] = useState(1);
  const [dbConnection, setDbConnection] = useState(null);
  const [schema, setSchema] = useState(null);
  const [generatedQueries, setGeneratedQueries] = useState([]);
  const [selectedQuery, setSelectedQuery] = useState(null);
  const [optimizedQuery, setOptimizedQuery] = useState(null);
  const [executionResults, setExecutionResults] = useState(null);

  const handleDatabaseConnected = (connectionInfo, schemaInfo) => {
    setDbConnection(connectionInfo);
    setSchema(schemaInfo);
    setCurrentStep(2);
  };

  const handleQueriesGenerated = (queries) => {
    setGeneratedQueries(queries);
    setCurrentStep(3);
  };

  const handleQuerySelected = (query) => {
    setSelectedQuery(query);
    setCurrentStep(4);
  };

  const handleQueryOptimized = (optimized) => {
    setOptimizedQuery(optimized);
    setCurrentStep(5);
  };

  const handleQueryExecuted = (results) => {
    setExecutionResults(results);
  };

  const resetApplication = () => {
    setCurrentStep(1);
    setDbConnection(null);
    setSchema(null);
    setGeneratedQueries([]);
    setSelectedQuery(null);
    setOptimizedQuery(null);
    setExecutionResults(null);
  };

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <AppBar position="static" elevation={0}>
        <Toolbar>
          <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
            SQL Query Optimizer
          </Typography>
          <Typography variant="body2" sx={{ opacity: 0.8 }}>
            Natural Language to SQL with AI Optimization
          </Typography>
        </Toolbar>
      </AppBar>

      <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
        <Box sx={{ mb: 4 }}>
          <Typography variant="h4" gutterBottom align="center">
            Intelligent SQL Query Generator & Optimizer
          </Typography>
          <Typography variant="body1" align="center" color="textSecondary" sx={{ mb: 3 }}>
            Connect your database, ask questions in natural language, and get optimized SQL queries
          </Typography>
        </Box>

        {/* Step 1: Database Connection */}
        {currentStep >= 1 && (
          <DatabaseConnection
            onConnectionSuccess={handleDatabaseConnected}
            isConnected={!!dbConnection}
            onReset={resetApplication}
          />
        )}

        {/* Step 2: Schema Viewer */}
        {currentStep >= 2 && schema && (
          <Box sx={{ mt: 4 }}>
            <SchemaViewer schema={schema} />
          </Box>
        )}

        {/* Step 3: Query Generation */}
        {currentStep >= 2 && dbConnection && (
          <Box sx={{ mt: 4 }}>
            <QueryGenerator
              onQueriesGenerated={handleQueriesGenerated}
              schema={schema}
            />
          </Box>
        )}

        {/* Step 4: Query Comparison & Selection */}
        {currentStep >= 3 && generatedQueries.length > 0 && (
          <Box sx={{ mt: 4 }}>
            <QueryComparison
              queries={generatedQueries}
              onQuerySelected={handleQuerySelected}
              selectedQuery={selectedQuery}
            />
          </Box>
        )}

        {/* Step 5: Query Optimization */}
        {currentStep >= 4 && selectedQuery && (
          <Box sx={{ mt: 4 }}>
            <QueryOptimizer
              originalQuery={selectedQuery}
              onOptimized={handleQueryOptimized}
              schema={schema}
            />
          </Box>
        )}

        {/* Step 6: Query Execution */}
        {currentStep >= 4 && (selectedQuery || optimizedQuery) && (
          <Box sx={{ mt: 4 }}>
            <QueryExecutor
              query={optimizedQuery || selectedQuery}
              onExecuted={handleQueryExecuted}
              results={executionResults}
            />
          </Box>
        )}
      </Container>
    </ThemeProvider>
  );
}

export default App;
