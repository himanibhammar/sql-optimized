import React, { useState, useEffect } from 'react';
import {
  Paper,
  Typography,
  Box,
  Button,
  Grid,
  Card,
  CardContent,
  CardActions,
  Alert,
  CircularProgress,
  Chip,
  Divider,
  Tabs,
  Tab,
  TableContainer,
  Table,
  TableHead,
  TableRow,
  TableCell,
  TableBody,
} from '@mui/material';
import {
  Compare as CompareIcon,
  Speed as SpeedIcon,
  TrendingUp as TrendingUpIcon,
  CheckCircle as CheckCircleIcon,
  Visibility as VisibilityIcon,
  PlayArrow as PlayArrowIcon,
} from '@mui/icons-material';
import { queryAPI } from '../services/api';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { tomorrow } from 'react-syntax-highlighter/dist/esm/styles/prism';

const QueryComparison = ({ queries, onQuerySelected, selectedQuery }) => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [comparisonData, setComparisonData] = useState(null);
  const [tabValue, setTabValue] = useState(0);

  useEffect(() => {
    if (queries.length > 0) {
      compareQueries();
    }
  }, [queries]);

  const compareQueries = async () => {
    setLoading(true);
    setError('');

    try {
      const result = await queryAPI.compareQueries(queries);
      
      if (result.success) {
        setComparisonData(result);
      } else {
        setError(result.error || 'Failed to compare queries');
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleQuerySelect = (query) => {
    onQuerySelected(query);
  };

  const getPerformanceColor = (score) => {
    if (score >= 80) return 'success';
    if (score >= 60) return 'warning';
    return 'error';
  };

  const getComplexityColor = (complexity) => {
    if (complexity <= 30) return 'success';
    if (complexity <= 60) return 'warning';
    return 'error';
  };

  const formatMetric = (value, unit = '') => {
    if (typeof value === 'number') {
      return `${value.toFixed(2)}${unit}`;
    }
    return value || 'N/A';
  };

  if (loading) {
    return (
      <Paper elevation={3} sx={{ p: 3, textAlign: 'center' }}>
        <CircularProgress />
        <Typography variant="body1" sx={{ mt: 2 }}>
          Analyzing and comparing queries...
        </Typography>
      </Paper>
    );
  }

  if (error) {
    return (
      <Paper elevation={3} sx={{ p: 3 }}>
        <Alert severity="error" onClose={() => setError('')}>
          {error}
        </Alert>
      </Paper>
    );
  }

  if (!comparisonData || !queries.length) {
    return null;
  }

  return (
    <Paper elevation={3} sx={{ p: 3 }}>
      <Box display="flex" alignItems="center" gap={2} mb={3}>
        <CompareIcon color="primary" />
        <Typography variant="h5">Query Comparison & Selection</Typography>
        <Chip 
          label={`${queries.length} queries`} 
          color="primary" 
          size="small" 
        />
      </Box>

      <Typography variant="body1" color="textSecondary" sx={{ mb: 3 }}>
        Compare the performance characteristics of generated queries and select the best one for optimization.
      </Typography>

      {/* Comparison Tabs */}
      <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 3 }}>
        <Tabs value={tabValue} onChange={(e, newValue) => setTabValue(newValue)}>
          <Tab label="Query Comparison" />
          <Tab label="Performance Metrics" />
          <Tab label="Recommendations" />
        </Tabs>
      </Box>

      {/* Tab Content */}
      {tabValue === 0 && (
        <Grid container spacing={3}>
          {queries.map((query, index) => {
            const comparisonResult = comparisonData.comparisons?.[index];
            const performanceMetrics = comparisonResult?.performance_metrics;
            const isSelected = selectedQuery === query;

            return (
              <Grid item xs={12} lg={6} key={index}>
                <Card 
                  variant={isSelected ? "elevation" : "outlined"}
                  elevation={isSelected ? 8 : 1}
                  sx={{ 
                    height: '100%',
                    border: isSelected ? 2 : 1,
                    borderColor: isSelected ? 'primary.main' : 'divider',
                    transition: 'all 0.3s ease',
                  }}
                >
                  <CardContent>
                    <Box display="flex" justifyContent="space-between" alignItems="flex-start" mb={2}>
                      <Typography variant="h6" gutterBottom>
                        {query.label || `Query ${index + 1}`}
                      </Typography>
                      {isSelected && (
                        <Chip 
                          label="Selected" 
                          color="primary" 
                          size="small"
                          icon={<CheckCircleIcon />}
                        />
                      )}
                    </Box>

                    <Chip 
                      label={query.approach || 'basic'} 
                      color={query.approach === 'optimized' ? 'primary' : 'default'}
                      size="small"
                      sx={{ mb: 2 }}
                    />

                    {/* Performance Metrics Summary */}
                    {performanceMetrics && (
                      <Box sx={{ mb: 2 }}>
                        <Grid container spacing={1}>
                          <Grid item xs={6}>
                            <Box textAlign="center" p={1} bgcolor="grey.50" borderRadius={1}>
                              <Typography variant="body2" color="textSecondary">
                                Performance Score
                              </Typography>
                              <Typography 
                                variant="h6" 
                                color={getPerformanceColor(performanceMetrics.performance_score)}
                              >
                                {performanceMetrics.performance_score || 0}/100
                              </Typography>
                            </Box>
                          </Grid>
                          <Grid item xs={6}>
                            <Box textAlign="center" p={1} bgcolor="grey.50" borderRadius={1}>
                              <Typography variant="body2" color="textSecondary">
                                Est. Cost
                              </Typography>
                              <Typography variant="h6" color="primary">
                                {formatMetric(performanceMetrics.estimated_cost?.estimated_cost)}
                              </Typography>
                            </Box>
                          </Grid>
                        </Grid>
                      </Box>
                    )}

                    {/* SQL Preview */}
                    <Box sx={{ mb: 2, maxHeight: 200, overflow: 'auto' }}>
                      <SyntaxHighlighter
                        language="sql"
                        style={tomorrow}
                        customStyle={{
                          borderRadius: '8px',
                          fontSize: '12px',
                          margin: 0,
                        }}
                      >
                        {query.sql.length > 300 ? query.sql.substring(0, 300) + '...' : query.sql}
                      </SyntaxHighlighter>
                    </Box>

                    {/* Quick Metrics */}
                    {performanceMetrics && (
                      <Box>
                        <Grid container spacing={1}>
                          <Grid item xs={4}>
                            <Typography variant="caption" color="textSecondary">
                              Complexity
                            </Typography>
                            <Typography 
                              variant="body2" 
                              color={getComplexityColor(performanceMetrics.complexity_factors?.overall_complexity)}
                            >
                              {performanceMetrics.complexity_factors?.overall_complexity || 0}
                            </Typography>
                          </Grid>
                          <Grid item xs={4}>
                            <Typography variant="caption" color="textSecondary">
                              Scalability
                            </Typography>
                            <Typography variant="body2">
                              {performanceMetrics.scalability_assessment?.scalability_level || 'Unknown'}
                            </Typography>
                          </Grid>
                          <Grid item xs={4}>
                            <Typography variant="caption" color="textSecondary">
                              Optimization
                            </Typography>
                            <Typography variant="body2">
                              {performanceMetrics.optimization_potential?.priority_level || 'Unknown'}
                            </Typography>
                          </Grid>
                        </Grid>
                      </Box>
                    )}
                  </CardContent>
                  
                  <CardActions>
                    <Button
                      variant={isSelected ? "contained" : "outlined"}
                      color="primary"
                      onClick={() => handleQuerySelect(query)}
                      startIcon={<CheckCircleIcon />}
                      fullWidth
                    >
                      {isSelected ? 'Selected' : 'Select This Query'}
                    </Button>
                  </CardActions>
                </Card>
              </Grid>
            );
          })}
        </Grid>
      )}

      {tabValue === 1 && (
        <Box>
          <Typography variant="h6" gutterBottom>
            Detailed Performance Metrics
          </Typography>
          
          <TableContainer component={Paper} variant="outlined">
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>Query</TableCell>
                  <TableCell align="center">Performance Score</TableCell>
                  <TableCell align="center">Estimated Cost</TableCell>
                  <TableCell align="center">Complexity</TableCell>
                  <TableCell align="center">Scalability</TableCell>
                  <TableCell align="center">CPU Usage</TableCell>
                  <TableCell align="center">Memory Usage</TableCell>
                  <TableCell align="center">I/O Usage</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {queries.map((query, index) => {
                  const metrics = comparisonData.comparisons?.[index]?.performance_metrics;
                  return (
                    <TableRow key={index} hover>
                      <TableCell>
                        <Box>
                          <Typography variant="body2" fontWeight="medium">
                            {query.label || `Query ${index + 1}`}
                          </Typography>
                          <Chip 
                            label={query.approach} 
                            size="small" 
                            variant="outlined"
                          />
                        </Box>
                      </TableCell>
                      <TableCell align="center">
                        <Chip
                          label={metrics?.performance_score || 0}
                          color={getPerformanceColor(metrics?.performance_score)}
                          size="small"
                        />
                      </TableCell>
                      <TableCell align="center">
                        {formatMetric(metrics?.estimated_cost?.estimated_cost)}
                      </TableCell>
                      <TableCell align="center">
                        <Chip
                          label={metrics?.complexity_factors?.overall_complexity || 0}
                          color={getComplexityColor(metrics?.complexity_factors?.overall_complexity)}
                          size="small"
                        />
                      </TableCell>
                      <TableCell align="center">
                        {metrics?.scalability_assessment?.scalability_level || 'Unknown'}
                      </TableCell>
                      <TableCell align="center">
                        {formatMetric(metrics?.resource_usage?.cpu_usage, '%')}
                      </TableCell>
                      <TableCell align="center">
                        {formatMetric(metrics?.resource_usage?.memory_usage, '%')}
                      </TableCell>
                      <TableCell align="center">
                        {formatMetric(metrics?.resource_usage?.io_usage, '%')}
                      </TableCell>
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>
          </TableContainer>
        </Box>
      )}

      {tabValue === 2 && (
        <Box>
          <Typography variant="h6" gutterBottom>
            Recommendations
          </Typography>
          
          {comparisonData.recommendation && (
            <Alert severity="info" sx={{ mb: 3 }}>
              <Typography variant="subtitle1" gutterBottom>
                Recommended Query: {comparisonData.recommendation.recommended_query}
              </Typography>
              <Typography variant="body2">
                {comparisonData.recommendation.reasoning}
              </Typography>
            </Alert>
          )}

          {comparisonData.summary && (
            <Grid container spacing={3}>
              <Grid item xs={12} md={6}>
                <Card variant="outlined">
                  <CardContent>
                    <Typography variant="h6" gutterBottom>
                      Performance Summary
                    </Typography>
                    <Box sx={{ mb: 2 }}>
                      <Typography variant="body2" color="textSecondary">
                        Best Performing Query
                      </Typography>
                      <Typography variant="h6" color="success.main">
                        {comparisonData.summary.best_performing}
                      </Typography>
                    </Box>
                    <Box sx={{ mb: 2 }}>
                      <Typography variant="body2" color="textSecondary">
                        Average Cost
                      </Typography>
                      <Typography variant="body1">
                        {formatMetric(comparisonData.summary.average_cost)}
                      </Typography>
                    </Box>
                    <Box>
                      <Typography variant="body2" color="textSecondary">
                        Cost Range
                      </Typography>
                      <Typography variant="body1">
                        {formatMetric(comparisonData.summary.cost_range?.min)} - {formatMetric(comparisonData.summary.cost_range?.max)}
                      </Typography>
                    </Box>
                  </CardContent>
                </Card>
              </Grid>
              
              <Grid item xs={12} md={6}>
                <Card variant="outlined">
                  <CardContent>
                    <Typography variant="h6" gutterBottom>
                      Next Steps
                    </Typography>
                    <Typography variant="body2" sx={{ mb: 2 }}>
                      1. Select the query that best fits your performance requirements
                    </Typography>
                    <Typography variant="body2" sx={{ mb: 2 }}>
                      2. Proceed to optimization for further performance improvements
                    </Typography>
                    <Typography variant="body2" sx={{ mb: 2 }}>
                      3. Execute and validate the results
                    </Typography>
                    <Button
                      variant="contained"
                      color="primary"
                      disabled={!selectedQuery}
                      startIcon={<TrendingUpIcon />}
                    >
                      Proceed to Optimization
                    </Button>
                  </CardContent>
                </Card>
              </Grid>
            </Grid>
          )}
        </Box>
      )}
    </Paper>
  );
};

export default QueryComparison;
