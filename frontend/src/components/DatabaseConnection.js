import React, { useState } from 'react';
import {
  Paper,
  Typography,
  TextField,
  Button,
  Box,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Grid,
  Alert,
  CircularProgress,
  Chip,
  Card,
  CardContent,
  Divider,
} from '@mui/material';
import {
  Storage as StorageIcon,
  CheckCircle as CheckCircleIcon,
  Cancel as CancelIcon,
  Refresh as RefreshIcon,
} from '@mui/icons-material';
import { databaseAPI } from '../services/api';

const DatabaseConnection = ({ onConnectionSuccess, isConnected, onReset }) => {
  const [dbConfig, setDbConfig] = useState({
    type: 'sqlite',
    host: 'localhost',
    port: '',
    user: '',
    password: '',
    database: '',
    path: 'database.db',
  });

  const [loading, setLoading] = useState(false);
  const [testing, setTesting] = useState(false);
  const [error, setError] = useState('');
  const [testResult, setTestResult] = useState(null);

  const dbTypes = [
    { value: 'sqlite', label: 'SQLite', defaultPort: '' },
    { value: 'mysql', label: 'MySQL', defaultPort: '3306' },
    { value: 'postgresql', label: 'PostgreSQL', defaultPort: '5432' },
  ];

  const handleInputChange = (field, value) => {
    setDbConfig(prev => ({
      ...prev,
      [field]: value,
    }));
    setError('');
    setTestResult(null);
  };

  const handleDbTypeChange = (type) => {
    const selectedDb = dbTypes.find(db => db.value === type);
    setDbConfig(prev => ({
      ...prev,
      type,
      port: selectedDb.defaultPort,
    }));
    setError('');
    setTestResult(null);
  };

  const testConnection = async () => {
    setTesting(true);
    setError('');
    setTestResult(null);

    try {
      const result = await databaseAPI.testConnection(dbConfig);
      setTestResult(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setTesting(false);
    }
  };

  const connectDatabase = async () => {
    setLoading(true);
    setError('');

    try {
      // Connect to database
      const connectionResult = await databaseAPI.connect(dbConfig);
      
      if (connectionResult.success) {
        // Get schema information
        const schemaResult = await databaseAPI.getSchema();
        
        if (schemaResult.success) {
          onConnectionSuccess(connectionResult, schemaResult.schema);
        } else {
          setError('Connected but failed to retrieve schema: ' + schemaResult.error);
        }
      } else {
        setError(connectionResult.error || 'Connection failed');
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const resetConnection = async () => {
    try {
      await databaseAPI.disconnect();
      setDbConfig({
        type: 'sqlite',
        host: 'localhost',
        port: '',
        user: '',
        password: '',
        database: '',
        path: 'database.db',
      });
      setError('');
      setTestResult(null);
      onReset();
    } catch (err) {
      console.error('Error during reset:', err);
    }
  };

  if (isConnected) {
    return (
      <Card elevation={3}>
        <CardContent>
          <Box display="flex" alignItems="center" justifyContent="space-between">
            <Box display="flex" alignItems="center" gap={2}>
              <CheckCircleIcon color="success" />
              <Box>
                <Typography variant="h6" color="success.main">
                  Database Connected
                </Typography>
                <Typography variant="body2" color="textSecondary">
                  {dbConfig.type.toUpperCase()} - {dbConfig.type === 'sqlite' ? dbConfig.path : `${dbConfig.host}:${dbConfig.port}/${dbConfig.database}`}
                </Typography>
              </Box>
            </Box>
            <Button
              variant="outlined"
              startIcon={<RefreshIcon />}
              onClick={resetConnection}
              color="warning"
            >
              Change Connection
            </Button>
          </Box>
        </CardContent>
      </Card>
    );
  }

  return (
    <Paper elevation={3} sx={{ p: 3 }}>
      <Box display="flex" alignItems="center" gap={2} mb={3}>
        <StorageIcon color="primary" />
        <Typography variant="h5">Database Connection</Typography>
      </Box>

      <Grid container spacing={3}>
        <Grid item xs={12}>
          <FormControl fullWidth>
            <InputLabel>Database Type</InputLabel>
            <Select
              value={dbConfig.type}
              label="Database Type"
              onChange={(e) => handleDbTypeChange(e.target.value)}
            >
              {dbTypes.map((db) => (
                <MenuItem key={db.value} value={db.value}>
                  {db.label}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
        </Grid>

        {dbConfig.type === 'sqlite' ? (
          <Grid item xs={12}>
            <TextField
              fullWidth
              label="Database Path"
              value={dbConfig.path}
              onChange={(e) => handleInputChange('path', e.target.value)}
              placeholder="e.g., database.db or /path/to/database.db"
              helperText="Path to your SQLite database file"
            />
          </Grid>
        ) : (
          <>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="Host"
                value={dbConfig.host}
                onChange={(e) => handleInputChange('host', e.target.value)}
                placeholder="localhost"
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="Port"
                value={dbConfig.port}
                onChange={(e) => handleInputChange('port', e.target.value)}
                placeholder={dbTypes.find(db => db.value === dbConfig.type)?.defaultPort}
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="Username"
                value={dbConfig.user}
                onChange={(e) => handleInputChange('user', e.target.value)}
                placeholder="username"
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="Password"
                type="password"
                value={dbConfig.password}
                onChange={(e) => handleInputChange('password', e.target.value)}
                placeholder="password"
              />
            </Grid>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Database Name"
                value={dbConfig.database}
                onChange={(e) => handleInputChange('database', e.target.value)}
                placeholder="database_name"
              />
            </Grid>
          </>
        )}

        {error && (
          <Grid item xs={12}>
            <Alert severity="error" onClose={() => setError('')}>
              {error}
            </Alert>
          </Grid>
        )}

        {testResult && (
          <Grid item xs={12}>
            <Alert 
              severity={testResult.success ? "success" : "error"}
              onClose={() => setTestResult(null)}
            >
              {testResult.success ? testResult.message : testResult.error}
            </Alert>
          </Grid>
        )}

        <Grid item xs={12}>
          <Box display="flex" gap={2} justifyContent="flex-end">
            <Button
              variant="outlined"
              onClick={testConnection}
              disabled={testing || loading}
              startIcon={testing ? <CircularProgress size={20} /> : null}
            >
              {testing ? 'Testing...' : 'Test Connection'}
            </Button>
            <Button
              variant="contained"
              onClick={connectDatabase}
              disabled={loading || testing}
              startIcon={loading ? <CircularProgress size={20} /> : null}
            >
              {loading ? 'Connecting...' : 'Connect & Continue'}
            </Button>
          </Box>
        </Grid>
      </Grid>
    </Paper>
  );
};

export default DatabaseConnection;
