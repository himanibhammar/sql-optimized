import React, { useState } from 'react';
import {
  Paper,
  Typography,
  Box,
  Button,
  Alert,
  CircularProgress,
  Grid,
  Card,
  CardContent,
  Divider,
  Tabs,
  Tab,
  Chip,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  TableContainer,
  Table,
  TableHead,
  TableRow,
  TableCell,
  TableBody,
} from '@mui/material';
import {
  TrendingUp as TrendingUpIcon,
  AutoFixHigh as AutoFixHighIcon,
  CompareArrows as CompareArrowsIcon,
  Speed as SpeedIcon,
  CheckCircle as CheckCircleIcon,
  Warning as WarningIcon,
  Info as InfoIcon,
  TrendingDown as TrendingDownIcon,
} from '@mui/icons-material';
import { optimizationAPI } from '../services/api';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { tomorrow } from 'react-syntax-highlighter/dist/esm/styles/prism';
import {

  IconButton,
  Tooltip,
  TextField,
} from '@mui/material';

import {

  ContentCopy as ContentCopyIcon,
  Edit as EditIcon,
} from '@mui/icons-material';


const QueryOptimizer = ({ originalQuery, onOptimized, schema }) => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [optimizationResult, setOptimizationResult] = useState(null);
  const [tabValue, setTabValue] = useState(0);
  const [editMode, setEditMode] = useState(false);
const [editableQuery, setEditableQuery] = useState(originalQuery.sql);
const [copied, setCopied] = useState(false);
// 🔁 Update editable query when new query is selected
React.useEffect(() => {
  setEditableQuery(originalQuery.sql);
  setOptimizationResult(null); // Optional: clear old result on new query
  setEditMode(false); // Optional: exit edit mode if it was on
}, [originalQuery]);



  const handleOptimize = async () => {
    setLoading(true);
    setError('');

    try {
      const result = await optimizationAPI.optimizeQuery(originalQuery.sql);
      
      if (result.success) {
        setOptimizationResult(result);
        onOptimized({
          ...result,
          original_query_info: originalQuery
        });
      } else {
        setError(result.error || 'Failed to optimize query');
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };
  const handleCopy = (text) => {
  navigator.clipboard.writeText(text);
  setCopied(true);
  setTimeout(() => setCopied(false), 1500);
};


  const getImprovementColor = (improvement) => {
    if (improvement > 20) return 'success';
    if (improvement > 10) return 'warning';
    if (improvement > 0) return 'info';
    return 'error';
  };

  const formatPercentage = (value) => {
    return `${value > 0 ? '+' : ''}${value.toFixed(1)}%`;
  };

  const renderComparison = () => {
    if (!optimizationResult?.analysis) return null;

    const original = optimizationResult.analysis.original;
    const optimized = optimizationResult.analysis.optimized;
    const comparison = optimizationResult.performance_comparison;

    return (
      <Grid container spacing={3}>
        {/* Performance Comparison */}
        <Grid item xs={12}>
          <Card variant="outlined">
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Performance Comparison
              </Typography>
              
              <Grid container spacing={2}>
                <Grid item xs={12} md={4}>
                  <Box textAlign="center" p={2} bgcolor="grey.50" borderRadius={2}>
                    <Typography variant="body2" color="textSecondary">
                      Performance Score
                    </Typography>
                    <Box display="flex" justifyContent="space-between" alignItems="center" mt={1}>
                      <Box textAlign="center">
                        <Typography variant="h6" color="error">
                          {original.performance_metrics?.performance_score || 0}
                        </Typography>
                        <Typography variant="caption">Original</Typography>
                      </Box>
                      <CompareArrowsIcon color="primary" />
                      <Box textAlign="center">
                        <Typography variant="h6" color="success.main">
                          {optimized.performance_metrics?.performance_score || 0}
                        </Typography>
                        <Typography variant="caption">Optimized</Typography>
                      </Box>
                    </Box>
                    {comparison?.performance_improvement && (
                      <Typography 
                        variant="body2" 
                        color={getImprovementColor(comparison.performance_improvement.improvement)}
                        sx={{ mt: 1 }}
                      >
                        {formatPercentage(comparison.performance_improvement.improvement_percentage)} improvement
                      </Typography>
                    )}
                  </Box>
                </Grid>

                <Grid item xs={12} md={4}>
                  <Box textAlign="center" p={2} bgcolor="grey.50" borderRadius={2}>
                    <Typography variant="body2" color="textSecondary">
                      Estimated Cost
                    </Typography>
                    <Box display="flex" justifyContent="space-between" alignItems="center" mt={1}>
                      <Box textAlign="center">
                        <Typography variant="h6" color="error">
                          {original.performance_metrics?.estimated_cost?.estimated_cost || 0}
                        </Typography>
                        <Typography variant="caption">Original</Typography>
                      </Box>
                      <TrendingDownIcon color="success" />
                      <Box textAlign="center">
                        <Typography variant="h6" color="success.main">
                          {optimized.performance_metrics?.estimated_cost?.estimated_cost || 0}
                        </Typography>
                        <Typography variant="caption">Optimized</Typography>
                      </Box>
                    </Box>
                    {comparison?.cost_reduction && (
                      <Typography 
                        variant="body2" 
                        color={getImprovementColor(comparison.cost_reduction.reduction_percentage)}
                        sx={{ mt: 1 }}
                      >
                        {formatPercentage(comparison.cost_reduction.reduction_percentage)} reduction
                      </Typography>
                    )}
                  </Box>
                </Grid>

                <Grid item xs={12} md={4}>
                  <Box textAlign="center" p={2} bgcolor="grey.50" borderRadius={2}>
                    <Typography variant="body2" color="textSecondary">
                      Complexity
                    </Typography>
                    <Box display="flex" justifyContent="space-between" alignItems="center" mt={1}>
                      <Box textAlign="center">
                        <Typography variant="h6" color="warning.main">
                          {original.performance_metrics?.complexity_factors?.overall_complexity || 0}
                        </Typography>
                        <Typography variant="caption">Original</Typography>
                      </Box>
                      <TrendingDownIcon color="success" />
                      <Box textAlign="center">
                        <Typography variant="h6" color="success.main">
                          {optimized.performance_metrics?.complexity_factors?.overall_complexity || 0}
                        </Typography>
                        <Typography variant="caption">Optimized</Typography>
                      </Box>
                    </Box>
                    {comparison?.complexity_change && (
                      <Typography 
                        variant="body2" 
                        color="success.main"
                        sx={{ mt: 1 }}
                      >
                        -{comparison.complexity_change.reduction} complexity reduction
                      </Typography>
                    )}
                  </Box>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>

        {/* Resource Usage Comparison */}
        <Grid item xs={12}>
          <Card variant="outlined">
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Resource Usage Comparison
              </Typography>
              
              <TableContainer>
                <Table size="small">
                  <TableHead>
                    <TableRow>
                      <TableCell>Resource</TableCell>
                      <TableCell align="center">Original</TableCell>
                      <TableCell align="center">Optimized</TableCell>
                      <TableCell align="center">Improvement</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    <TableRow>
                      <TableCell>CPU Usage</TableCell>
                      <TableCell align="center">
                        {original.performance_metrics?.resource_usage?.cpu_usage || 0}%
                      </TableCell>
                      <TableCell align="center">
                        {optimized.performance_metrics?.resource_usage?.cpu_usage || 0}%
                      </TableCell>
                      <TableCell align="center">
                        <Chip 
                          label="Improved" 
                          color="success" 
                          size="small"
                        />
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell>Memory Usage</TableCell>
                      <TableCell align="center">
                        {original.performance_metrics?.resource_usage?.memory_usage || 0}%
                      </TableCell>
                      <TableCell align="center">
                        {optimized.performance_metrics?.resource_usage?.memory_usage || 0}%
                      </TableCell>
                      <TableCell align="center">
                        <Chip 
                          label="Improved" 
                          color="success" 
                          size="small"
                        />
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell>I/O Usage</TableCell>
                      <TableCell align="center">
                        {original.performance_metrics?.resource_usage?.io_usage || 0}%
                      </TableCell>
                      <TableCell align="center">
                        {optimized.performance_metrics?.resource_usage?.io_usage || 0}%
                      </TableCell>
                      <TableCell align="center">
                        <Chip 
                          label="Improved" 
                          color="success" 
                          size="small"
                        />
                      </TableCell>
                    </TableRow>
                  </TableBody>
                </Table>
              </TableContainer>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    );
  };

  return (
    <Paper elevation={3} sx={{ p: 3 }}>
      <Box display="flex" alignItems="center" gap={2} mb={3}>
        <AutoFixHighIcon color="primary" />
        <Typography variant="h5">Query Optimization</Typography>
        <Chip 
          label="AI-Powered" 
          color="primary" 
          size="small"
          icon={<TrendingUpIcon />}
        />
      </Box>

      <Typography variant="body1" color="textSecondary" sx={{ mb: 3 }}>
        Our AI will analyze your selected query and provide an optimized version with performance improvements.
      </Typography>

      {/* Original Query Info */}
      <Card variant="outlined" sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            Selected Query: {originalQuery.label}
          </Typography>
          <Box display="flex" gap={1} mb={2}>
            <Chip 
              label={originalQuery.approach} 
              color="primary" 
              size="small"
            />
            {originalQuery.analysis && (
              <Chip 
                label={`Complexity: ${originalQuery.analysis.complexity_score}/100`}
                variant="outlined"
                size="small"
              />
            )}
          </Box>
          
          <Box position="relative">
  {!editMode ? (
    <>
      <SyntaxHighlighter
        language="sql"
        style={tomorrow}
        customStyle={{
          borderRadius: '8px',
          fontSize: '14px',
          margin: 0,
        }}
      >
        {editableQuery}
      </SyntaxHighlighter>
      <Box position="absolute" top={8} right={8} display="flex" gap={1}>
        <Tooltip title="Edit">
  <IconButton onClick={() => setEditMode(true)} size="small">
    <EditIcon fontSize="small" sx={{ color: '#ffffff' }} />
  </IconButton>
</Tooltip>
<Tooltip title={copied ? "Copied!" : "Copy"}>
  <IconButton onClick={() => handleCopy(editableQuery)} size="small">
    <ContentCopyIcon fontSize="small" sx={{ color: '#ffffff' }} />
  </IconButton>
</Tooltip>

      </Box>
    </>
  ) : (
    <>
      <TextField
        fullWidth
        multiline
        minRows={4}
        value={editableQuery}
        onChange={(e) => setEditableQuery(e.target.value)}
        sx={{ fontFamily: 'monospace', mb: 1 }}
      />
      <Box display="flex" justifyContent="flex-end" gap={1}>
        <Button
          variant="outlined"
          size="small"
          onClick={() => {
            setEditMode(false);
            setEditableQuery(originalQuery.sql); // Reset on cancel
          }}
        >
          Cancel
        </Button>
        <Button
          variant="contained"
          size="small"
          onClick={() => {
            setEditMode(false);
            // If you want to actually update originalQuery, you can do it via prop callback
          }}
        >
          Save
        </Button>
      </Box>
    </>
  )}
</Box>

        </CardContent>
      </Card>

      {/* Optimize Button */}
      {!optimizationResult && (
        <Box textAlign="center" sx={{ mb: 3 }}>
          <Button
            variant="contained"
            size="large"
            startIcon={loading ? <CircularProgress size={20} /> : <AutoFixHighIcon />}
            onClick={handleOptimize}
            disabled={loading}
            sx={{ minWidth: 200 }}
          >
            {loading ? 'Optimizing Query...' : 'Optimize Query'}
          </Button>
        </Box>
      )}

      {/* Error Display */}
      {error && (
        <Alert severity="error" sx={{ mb: 3 }} onClose={() => setError('')}>
          {error}
        </Alert>
      )}

      {/* Optimization Results */}
      {optimizationResult && (
        <Box>
          <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 3 }}>
            <Tabs value={tabValue} onChange={(e, newValue) => setTabValue(newValue)}>
              <Tab label="Optimized Query" />
              <Tab label="Performance Comparison" />
              <Tab label="Explanation" />
            </Tabs>
          </Box>

          {/* Tab Content */}
          {tabValue === 0 && (
            <Box>
              <Card variant="outlined" sx={{ mb: 3 }}>
                <CardContent>
                  <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
                    <Typography variant="h6">
                      Optimized Query
                    </Typography>
                    <Chip 
                      label="AI Optimized" 
                      color="success" 
                      icon={<CheckCircleIcon />}
                    />
                  </Box>
                  
                  <SyntaxHighlighter
                    language="sql"
                    style={tomorrow}
                    customStyle={{
                      borderRadius: '8px',
                      fontSize: '14px',
                      margin: 0,
                    }}
                  >
                    {optimizationResult.optimized_query}
                  </SyntaxHighlighter>
                </CardContent>
              </Card>

              <Alert severity="success" sx={{ mb: 2 }}>
                <Typography variant="subtitle1" gutterBottom>
                  Optimization Complete
                </Typography>
                <Typography variant="body2">
                  {optimizationResult.performance_impact}
                </Typography>
              </Alert>
            </Box>
          )}

          {tabValue === 1 && renderComparison()}

          {tabValue === 2 && (
            <Box>
              <Card variant="outlined">
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    Optimization Explanation
                  </Typography>
                  
                  <Typography variant="body1" sx={{ mb: 3, lineHeight: 1.6 }}>
                    {optimizationResult.optimization_explanation}
                  </Typography>

                  <Divider sx={{ my: 2 }} />

                  <Typography variant="h6" gutterBottom>
                    Expected Performance Impact
                  </Typography>
                  
                  <Box sx={{ mb: 3 }}>
                    <Alert severity="info">
                      {optimizationResult.performance_impact}
                    </Alert>
                  </Box>

                  <Typography variant="h6" gutterBottom>
                    Model Information
                  </Typography>
                  
                  <Box>
                    <Chip 
                      label={`Optimized by: ${optimizationResult.model_used}`}
                      variant="outlined"
                      color="primary"
                    />
                  </Box>
                </CardContent>
              </Card>
            </Box>
          )}
        </Box>
      )}
    </Paper>
  );
};

export default QueryOptimizer;
