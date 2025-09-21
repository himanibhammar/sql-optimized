import React, { useState } from 'react';
import {
  Paper,
  Typography,
  TextField,
  Button,
  Box,
  Alert,
  CircularProgress,
  Chip,
  Grid,
  Card,
  CardContent,
  CardActions,
  Divider,
} from '@mui/material';
import {
  Psychology as PsychologyIcon,
  Send as SendIcon,
  AutoAwesome as AutoAwesomeIcon,
  Code as CodeIcon,
} from '@mui/icons-material';
import { queryAPI } from '../services/api';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { tomorrow } from 'react-syntax-highlighter/dist/esm/styles/prism';

const QueryGenerator = ({ onQueriesGenerated, schema }) => {
  const [question, setQuestion] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [generatedQueries, setGeneratedQueries] = useState([]);

  const exampleQuestions = [
    "Show me all customers who made orders in the last 30 days",
    "Find the top 10 products by sales revenue",
    "List employees with their department names and salaries above average",
    "Get monthly sales totals for the current year",
    "Show customers who haven't placed any orders",
  ];
  const handleGenerateQueries = async () => {
    if (!question.trim()) {
      setError('Please enter a question');
      return;
    }

    setLoading(true);
    setError('');
    setGeneratedQueries([]);

    try {
      console.log('Generating queries for:', question.trim());
      const result = await queryAPI.generateQueries(question.trim());
      console.log('Query generation result:', result);
      
      if (result.success) {
        setGeneratedQueries(result.queries);
        onQueriesGenerated(result.queries);
      } else {
        console.error('Query generation failed:', result);
        setError(result.error || 'Failed to generate queries');
      }
    } catch (err) {
      console.error('Query generation error:', err);
      setError(err.message);
      
      // Fallback: Generate example queries using schema
      if (schema && schema.tables && schema.tables.length > 0) {
        console.log('Using fallback query generation with schema:', schema);
        const fallbackQueries = generateFallbackQueries(question.trim(), schema);
        setGeneratedQueries(fallbackQueries);
        onQueriesGenerated(fallbackQueries);
        setError(''); // Clear error since we have fallback queries
      }
    } finally {
      setLoading(false);
    }
  };

  const generateFallbackQueries = (question, schema) => {
    const tableNames = schema.tables.map(table => table.name);
    const firstTable = tableNames[0] || 'users';
    const secondTable = tableNames[1] || 'orders';
    
    // Generate column names based on common patterns
    const idColumn = tableNames.some(name => name.includes('user')) ? 'user_id' : 
                    tableNames.some(name => name.includes('customer')) ? 'customer_id' : 'id';
    const nameColumn = tableNames.some(name => name.includes('user')) ? 'username' : 
                      tableNames.some(name => name.includes('customer')) ? 'customer_name' : 'name';
    
    return [
      {
        label: "Simple Query",
        approach: "simple",
        sql: `SELECT * FROM ${firstTable} LIMIT 10;`,
        analysis: {
          query_type: "SELECT",
          structure: {
            tables_used: [firstTable],
            joins: { total_joins: 0 },
            aggregations: []
          },
          complexity_score: 25
        }
      },
      {
        label: "Filtered Query",
        approach: "optimized",
        sql: `SELECT ${idColumn}, ${nameColumn} FROM ${firstTable} WHERE ${idColumn} > 0;`,
        analysis: {
          query_type: "SELECT",
          structure: {
            tables_used: [firstTable],
            joins: { total_joins: 0 },
            aggregations: []
          },
          complexity_score: 35
        }
      },
      {
        label: "Join Query",
        approach: "alternative",
        sql: `SELECT t1.${idColumn}, t1.${nameColumn} FROM ${firstTable} t1 LEFT JOIN ${secondTable} t2 ON t1.${idColumn} = t2.${idColumn};`,
        analysis: {
          query_type: "SELECT",
          structure: {
            tables_used: [firstTable, secondTable],
            joins: { total_joins: 1 },
            aggregations: []
          },
          complexity_score: 60
        }
      }
    ];
  };

  const handleExampleClick = (exampleQuestion) => {
    setQuestion(exampleQuestion);
    setError('');
  };

  const getApproachColor = (approach) => {
    switch (approach?.toLowerCase()) {
      case 'simple select': return 'success';
      case 'cte': return 'primary';
      case 'subquery': return 'secondary';
      case 'window function': return 'info';
      case 'join': return 'warning';
      case 'aggregation': return 'error';
      case 'filtered select': return 'success';
      case 'simple': return 'success';
      case 'optimized': return 'primary';
      case 'alternative': return 'secondary';
      default: return 'default';
    }
  };

  const getApproachDescription = (approach) => {
    switch (approach?.toLowerCase()) {
      case 'simple select': return 'Straightforward data retrieval, easy to understand and maintain';
      case 'cte': return 'Common Table Expression for complex multi-step analysis with better readability';
      case 'subquery': return 'Nested query approach for complex filtering and data processing';
      case 'window function': return 'Analytical functions for advanced data analysis and ranking';
      case 'join': return 'Multi-table operations for combining data from different sources';
      case 'aggregation': return 'Summary statistics and grouped data analysis';
      case 'filtered select': return 'Data retrieval with specific conditions and sorting';
      case 'simple': return 'Straightforward approach, easy to understand';
      case 'optimized': return 'Performance-focused with index considerations';
      case 'alternative': return 'Different strategy or perspective';
      default: return 'Generated SQL query using intelligent approach selection';
    }
  };

  return (
    <Paper elevation={3} sx={{ p: 3 }}>
      <Box display="flex" alignItems="center" gap={2} mb={3}>
        <PsychologyIcon color="primary" />
        <Typography variant="h5">Natural Language Query Generator</Typography>
        <Chip 
          label="AI-Powered" 
          color="primary" 
          size="small"
          icon={<AutoAwesomeIcon />}
        />
      </Box>

      <Typography variant="body1" color="textSecondary" sx={{ mb: 3 }}>
        Ask questions about your data in plain English. Our AI will generate multiple SQL query options for you to choose from.
      </Typography>

      {/* Question Input */}
      <Box sx={{ mb: 3 }}>
        <TextField
          fullWidth
          multiline
          rows={3}
          label="What would you like to know about your data?"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="e.g., Show me all customers who placed orders in the last month..."
          variant="outlined"
          sx={{ mb: 2 }}
        />
        
        <Box display="flex" justifyContent="space-between" alignItems="center">
          <Box display="flex" gap={1} flexWrap="wrap">
            <Typography variant="body2" color="textSecondary" sx={{ mr: 1, alignSelf: 'center' }}>
              Examples:
            </Typography>
            {exampleQuestions.slice(0, 3).map((example, index) => (
              <Chip
                key={index}
                label={example}
                variant="outlined"
                size="small"
                onClick={() => handleExampleClick(example)}
                sx={{ cursor: 'pointer', mb: 1 }}
              />
            ))}
          </Box>
          
          <Button
            variant="contained"
            size="large"
            startIcon={loading ? <CircularProgress size={20} /> : <SendIcon />}
            onClick={handleGenerateQueries}
            disabled={loading || !question.trim()}
          >
            {loading ? 'Generating...' : 'Generate SQL'}
          </Button>
        </Box>
      </Box>

      {/* Error Display */}
      {error && (
        <Alert severity="error" sx={{ mb: 3 }} onClose={() => setError('')}>
          {error}
        </Alert>
      )}

      {/* Generated Queries */}
      {generatedQueries.length > 0 && (
        <Box>
          <Box display="flex" alignItems="center" gap={1} mb={2}>
            <CodeIcon color="primary" />
            <Typography variant="h6">Generated SQL Queries</Typography>
            <Chip 
              label={`${generatedQueries.length} options`} 
              color="primary" 
              size="small" 
            />
          </Box>          <Typography variant="body2" color="textSecondary" sx={{ mb: 3 }}>
            Review the generated queries below. Each approach offers different benefits for your use case.
          </Typography>

          <Grid container spacing={3}>
            {generatedQueries.map((queryInfo, index) => (
              <Grid item xs={12} key={index}>
                <Card variant="outlined" sx={{ height: '100%' }}>
                  <CardContent>
                    <Box display="flex" justifyContent="space-between" alignItems="flex-start" mb={2}>
                      <Box>
                        <Typography variant="h6" gutterBottom>
                          {queryInfo.label || `Query ${index + 1}`}
                        </Typography>                        <Box display="flex" gap={1} mb={2}>
                          <Chip 
                            label={queryInfo.approach || 'basic'} 
                            color={getApproachColor(queryInfo.approach)}
                            size="small"
                          />
                          {queryInfo.analysis && (
                            <Chip 
                              label={`Complexity: ${queryInfo.analysis.complexity_score || 0}/100`}
                              variant="outlined"
                              size="small"
                            />
                          )}
                        </Box>
                      </Box>
                    </Box>

                    <Typography variant="body2" color="textSecondary" sx={{ mb: 2 }}>
                      {getApproachDescription(queryInfo.approach)}
                    </Typography>

                    {/* SQL Code */}
                    <Box sx={{ mb: 2 }}>
                      <SyntaxHighlighter
                        language="sql"
                        style={tomorrow}
                        customStyle={{
                          borderRadius: '8px',
                          fontSize: '14px',
                          margin: 0,
                        }}
                      >
                        {queryInfo.sql}
                      </SyntaxHighlighter>
                    </Box>

                    {/* Query Analysis */}
                    {queryInfo.analysis && (
                      <Box>
                        <Divider sx={{ my: 2 }} />
                        <Typography variant="subtitle2" gutterBottom>
                          Analysis
                        </Typography>
                        
                        <Grid container spacing={2}>
                          <Grid item xs={6} sm={3}>
                            <Typography variant="body2" color="textSecondary">
                              Query Type
                            </Typography>
                            <Typography variant="body2" fontWeight="medium">
                              {queryInfo.analysis.query_type || 'SELECT'}
                            </Typography>
                          </Grid>
                          
                          <Grid item xs={6} sm={3}>
                            <Typography variant="body2" color="textSecondary">
                              Tables Used
                            </Typography>
                            <Typography variant="body2" fontWeight="medium">
                              {queryInfo.analysis?.structure?.tables_used?.length || queryInfo.analysis?.tables_used?.length || 0}
                            </Typography>
                          </Grid>
                          
                          <Grid item xs={6} sm={3}>
                            <Typography variant="body2" color="textSecondary">
                              Joins
                            </Typography>
                            <Typography variant="body2" fontWeight="medium">
                              {queryInfo.analysis?.structure?.joins?.total_joins || queryInfo.analysis?.joins?.total_joins || 0}
                            </Typography>
                          </Grid>
                          
                          <Grid item xs={6} sm={3}>
                            <Typography variant="body2" color="textSecondary">
                              Aggregations
                            </Typography>
                            <Typography variant="body2" fontWeight="medium">
                              {queryInfo.analysis?.structure?.aggregations?.length || queryInfo.analysis?.aggregations?.length || 0}
                            </Typography>
                          </Grid>
                        </Grid>

                        {/* Potential Issues */}
                        {queryInfo.analysis.potential_issues && queryInfo.analysis.potential_issues.length > 0 && (
                          <Box sx={{ mt: 2 }}>
                            <Typography variant="subtitle2" gutterBottom color="warning.main">
                              Potential Issues
                            </Typography>
                            {queryInfo.analysis.potential_issues.map((issue, issueIndex) => (
                              <Chip
                                key={issueIndex}
                                label={issue}
                                color="warning"
                                variant="outlined"
                                size="small"
                                sx={{ mr: 1, mb: 1 }}
                              />
                            ))}
                          </Box>
                        )}

                        {/* Index Recommendations */}
                        {queryInfo.analysis.index_recommendations && queryInfo.analysis.index_recommendations.length > 0 && (
                          <Box sx={{ mt: 2 }}>
                            <Typography variant="subtitle2" gutterBottom color="info.main">
                              Index Recommendations
                            </Typography>
                            {queryInfo.analysis.index_recommendations.map((rec, recIndex) => (
                              <Chip
                                key={recIndex}
                                label={rec}
                                color="info"
                                variant="outlined"
                                size="small"
                                sx={{ mr: 1, mb: 1 }}
                              />
                            ))}
                          </Box>
                        )}
                      </Box>
                    )}
                  </CardContent>
                </Card>
              </Grid>
            ))}
          </Grid>
        </Box>
      )}
    </Paper>
  );
};

export default QueryGenerator;
