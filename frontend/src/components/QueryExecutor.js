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
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  Divider,
  Tabs,
  Tab,
} from '@mui/material';
import {
  PlayArrow as PlayArrowIcon,
  Storage as StorageIcon,
  Timer as TimerIcon,
  Assessment as AssessmentIcon,
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
} from '@mui/icons-material';
import { queryAPI } from '../services/api';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { tomorrow } from 'react-syntax-highlighter/dist/esm/styles/prism';
import {
  TextField,
  IconButton,
  Tooltip,
} from '@mui/material';
import {
  ContentCopy as ContentCopyIcon,
  Edit as EditIcon,
} from '@mui/icons-material';



const QueryExecutor = ({ query, onExecuted, results }) => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [executionResults, setExecutionResults] = useState(results);
  const [editMode, setEditMode] = useState(false);
  const [editableQuery, setEditableQuery] = useState(query?.optimized_query || query?.sql || '');
  const [copied, setCopied] = useState(false);
React.useEffect(() => {
  setEditableQuery(query?.optimized_query || query?.sql || '');
  setExecutionResults(null); // Optional: reset results when query changes
  setEditMode(false);        // Optional: exit edit mode
}, [query]);

  const [tabValue, setTabValue] = useState(0);  const executeQuery = async () => {
    setLoading(true);
    setError('');

    try {
  const queryToExecute = editableQuery;
      
      if (!queryToExecute) {
        setError('No query available to execute');
        setLoading(false);
        return;
      }
      
      const result = await queryAPI.executeQuery(queryToExecute);
      
      if (result.success) {
        setExecutionResults(result);
        onExecuted(result);
      } else {
        setError(result.error || 'Query execution failed');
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

  const formatExecutionTime = (time) => {
    if (time < 1000) {
      return `${time.toFixed(2)} ms`;
    } else {
      return `${(time / 1000).toFixed(2)} s`;
    }
  };

  const renderResultsTable = () => {
    if (!executionResults?.data || executionResults.data.length === 0) {
      return (
        <Alert severity="info">
          No data returned from the query.
        </Alert>
      );
    }

    const columns = executionResults.columns || Object.keys(executionResults.data[0]);
    
    return (
      <TableContainer sx={{ maxHeight: 600, overflow: 'auto' }}>
        <Table stickyHeader>
          <TableHead>
            <TableRow>
              {columns.map((column) => (
                <TableCell key={column} sx={{ fontWeight: 'bold', bgcolor: 'grey.100' }}>
                  {column}
                </TableCell>
              ))}
            </TableRow>
          </TableHead>
          <TableBody>
            {executionResults.data.slice(0, 1000).map((row, index) => (
              <TableRow key={index} hover>
                {columns.map((column) => (
                  <TableCell key={column}>
                    {row[column] !== null && row[column] !== undefined 
                      ? String(row[column]) 
                      : <span style={{ color: '#999', fontStyle: 'italic' }}>NULL</span>
                    }
                  </TableCell>
                ))}
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>
    );  };  // Define helper functions before the safety check
  const getQueryType = () => {
    const sql = query?.optimized_query || query?.sql || '';
    if (!sql || typeof sql !== 'string') return 'UNKNOWN';
    
    const trimmed = sql.trim().toUpperCase();
    
    if (trimmed.startsWith('SELECT')) return 'SELECT';
    if (trimmed.startsWith('INSERT')) return 'INSERT';
    if (trimmed.startsWith('UPDATE')) return 'UPDATE';
    if (trimmed.startsWith('DELETE')) return 'DELETE';
    if (trimmed.startsWith('CREATE')) return 'CREATE';
    return 'UNKNOWN';
  };

  // Safety check - don't render if query is not properly defined
  if (!query || (!query.sql && !query.optimized_query)) {
    return null;
  }

  const isSelectQuery = getQueryType() === 'SELECT';

  return (
    <Paper elevation={3} sx={{ p: 3 }}>
      <Box display="flex" alignItems="center" gap={2} mb={3}>
        <PlayArrowIcon color="primary" />
        <Typography variant="h5">Query Execution</Typography>
        <Chip 
          label={getQueryType()} 
          color="primary" 
          size="small"
        />
      </Box>      <Typography variant="body1" color="textSecondary" sx={{ mb: 3 }}>
        Execute your {query.optimized_query ? 'optimized' : 'selected'} query and view the results.
      </Typography>

      {/* Query Display */}
      <Card variant="outlined" sx={{ mb: 3 }}>
        <CardContent>
          <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
            <Typography variant="h6">
              {query.optimized_query ? 'Optimized Query' : 'Selected Query'}
            </Typography>
            {query.optimized_query && (
              <Chip 
                label="AI Optimized" 
                color="success" 
                size="small"
                icon={<CheckCircleIcon />}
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
            setEditableQuery(query?.optimized_query || query?.sql || '');
          }}
        >
          Cancel
        </Button>
        <Button
          variant="contained"
          size="small"
          onClick={() => {
            setEditMode(false);
            // You can optionally propagate this change up with a callback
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

      {/* Execute Button */}
      {!executionResults && (
        <Box textAlign="center" sx={{ mb: 3 }}>
          <Button
            variant="contained"
            size="large"
            startIcon={loading ? <CircularProgress size={20} /> : <PlayArrowIcon />}
            onClick={executeQuery}
            disabled={loading}
            sx={{ minWidth: 200 }}
          >
            {loading ? 'Executing...' : 'Execute Query'}
          </Button>
        </Box>
      )}

      {/* Error Display */}
      {error && (
        <Alert 
          severity="error" 
          sx={{ mb: 3 }} 
          onClose={() => setError('')}
          icon={<ErrorIcon />}
        >
          <Typography variant="subtitle1" gutterBottom>
            Execution Error
          </Typography>
          {error}
        </Alert>
      )}

      {/* Execution Results */}
      {executionResults && (
        <Box>
          {/* Success Alert */}
          <Alert severity="success" sx={{ mb: 3 }}>
            <Typography variant="subtitle1" gutterBottom>
              Query Executed Successfully
            </Typography>
            <Box display="flex" gap={3} mt={1}>
              {isSelectQuery && (
                <Typography variant="body2">
                  <strong>Rows Returned:</strong> {executionResults.row_count || executionResults.data?.length || 0}
                </Typography>
              )}
              {executionResults.rows_affected !== undefined && (
                <Typography variant="body2">
                  <strong>Rows Affected:</strong> {executionResults.rows_affected}
                </Typography>
              )}
              {executionResults.execution_time && (
                <Typography variant="body2">
                  <strong>Execution Time:</strong> {formatExecutionTime(executionResults.execution_time)}
                </Typography>
              )}
            </Box>
          </Alert>

          {/* Execution Statistics */}
          <Grid container spacing={2} sx={{ mb: 3 }}>
            <Grid item xs={12} sm={4}>
              <Card variant="outlined">
                <CardContent sx={{ textAlign: 'center', py: 2 }}>
                  <StorageIcon color="primary" sx={{ fontSize: 40, mb: 1 }} />
                  <Typography variant="h4" color="primary">
                    {isSelectQuery 
                      ? (executionResults.row_count || executionResults.data?.length || 0)
                      : (executionResults.rows_affected || 0)
                    }
                  </Typography>
                  <Typography variant="body2" color="textSecondary">
                    {isSelectQuery ? 'Rows Returned' : 'Rows Affected'}
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            
            {executionResults.execution_time && (
              <Grid item xs={12} sm={4}>
                <Card variant="outlined">
                  <CardContent sx={{ textAlign: 'center', py: 2 }}>
                    <TimerIcon color="success" sx={{ fontSize: 40, mb: 1 }} />
                    <Typography variant="h4" color="success.main">
                      {formatExecutionTime(executionResults.execution_time)}
                    </Typography>
                    <Typography variant="body2" color="textSecondary">
                      Execution Time
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
            )}
            
            {isSelectQuery && executionResults.columns && (
              <Grid item xs={12} sm={4}>
                <Card variant="outlined">
                  <CardContent sx={{ textAlign: 'center', py: 2 }}>
                    <AssessmentIcon color="info" sx={{ fontSize: 40, mb: 1 }} />
                    <Typography variant="h4" color="info.main">
                      {executionResults.columns.length}
                    </Typography>
                    <Typography variant="body2" color="textSecondary">
                      Columns
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
            )}
          </Grid>

          {/* Results Tabs (for SELECT queries) */}
          {isSelectQuery && executionResults.data && (
            <Box>
              <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 3 }}>
                <Tabs value={tabValue} onChange={(e, newValue) => setTabValue(newValue)}>
                  <Tab label="Query Results" />
                  <Tab label="Column Information" />
                </Tabs>
              </Box>

              {/* Tab Content */}
              {tabValue === 0 && (
                <Card variant="outlined">
                  <CardContent>
                    <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
                      <Typography variant="h6">
                        Query Results
                      </Typography>
                      {executionResults.data.length > 1000 && (
                        <Chip 
                          label={`Showing first 1000 of ${executionResults.data.length} rows`}
                          color="warning"
                          variant="outlined"
                          size="small"
                        />
                      )}
                    </Box>
                    
                    {renderResultsTable()}
                  </CardContent>
                </Card>
              )}

              {tabValue === 1 && (
                <Card variant="outlined">
                  <CardContent>
                    <Typography variant="h6" gutterBottom>
                      Column Information
                    </Typography>
                    
                    <TableContainer>
                      <Table>
                        <TableHead>
                          <TableRow>
                            <TableCell>Column Name</TableCell>
                            <TableCell>Sample Value</TableCell>
                            <TableCell>Data Type</TableCell>
                          </TableRow>
                        </TableHead>
                        <TableBody>
                          {executionResults.columns?.map((column, index) => {
                            const sampleValue = executionResults.data[0]?.[column];
                            return (
                              <TableRow key={index}>
                                <TableCell>
                                  <Typography variant="body2" fontWeight="medium">
                                    {column}
                                  </Typography>
                                </TableCell>
                                <TableCell>
                                  <Typography variant="body2" color="textSecondary">
                                    {sampleValue !== null && sampleValue !== undefined 
                                      ? String(sampleValue).substring(0, 50) + (String(sampleValue).length > 50 ? '...' : '')
                                      : 'NULL'
                                    }
                                  </Typography>
                                </TableCell>
                                <TableCell>
                                  <Chip 
                                    label={typeof sampleValue} 
                                    size="small" 
                                    variant="outlined"
                                  />
                                </TableCell>
                              </TableRow>
                            );
                          })}
                        </TableBody>
                      </Table>
                    </TableContainer>
                  </CardContent>
                </Card>
              )}
            </Box>
          )}

          {/* Re-execute Button */}
          <Box textAlign="center" sx={{ mt: 3 }}>
            <Button
              variant="outlined"
              startIcon={<PlayArrowIcon />}
              onClick={executeQuery}
              disabled={loading}
            >
              Execute Again
            </Button>
          </Box>
        </Box>
      )}
    </Paper>
  );
};

export default QueryExecutor;
