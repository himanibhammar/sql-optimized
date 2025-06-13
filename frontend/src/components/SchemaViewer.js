import React, { useState } from 'react';
import {
  Paper,
  Typography,
  Box,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  IconButton,
  Collapse,
  Grid,
  Card,
  CardContent,
} from '@mui/material';
import {
  ExpandMore as ExpandMoreIcon,
  KeyboardArrowDown as KeyboardArrowDownIcon,
  KeyboardArrowUp as KeyboardArrowUpIcon,
  Storage as StorageIcon,
  TableChart as TableChartIcon,
  VpnKey as VpnKeyIcon,
  Link as LinkIcon,
  Speed as SpeedIcon,
} from '@mui/icons-material';

const SchemaViewer = ({ schema }) => {
  const [expandedTables, setExpandedTables] = useState({});
  const [selectedTable, setSelectedTable] = useState(null);

  if (!schema || !schema.tables) {
    return null;
  }

  const handleTableToggle = (tableName) => {
    setExpandedTables(prev => ({
      ...prev,
      [tableName]: !prev[tableName]
    }));
  };

  const getColumnTypeColor = (type) => {
    const typeStr = type.toString().toLowerCase();
    if (typeStr.includes('int') || typeStr.includes('number')) return 'primary';
    if (typeStr.includes('varchar') || typeStr.includes('text') || typeStr.includes('char')) return 'secondary';
    if (typeStr.includes('date') || typeStr.includes('time')) return 'warning';
    if (typeStr.includes('bool')) return 'success';
    return 'default';
  };
  const TableRowComponent = ({ table, tableName }) => {
    const isExpanded = expandedTables[tableName];
    
    return (
      <>
        <TableRow 
          hover 
          onClick={() => handleTableToggle(tableName)}
          sx={{ cursor: 'pointer', '& > *': { borderBottom: 'unset' } }}
        >
          <TableCell>
            <Box display="flex" alignItems="center" gap={1}>
              <IconButton size="small">
                {isExpanded ? <KeyboardArrowUpIcon /> : <KeyboardArrowDownIcon />}
              </IconButton>
              <TableChartIcon color="primary" />
              <Typography variant="subtitle1" fontWeight="medium">
                {tableName}
              </Typography>
            </Box>
          </TableCell>
          <TableCell align="center">
            <Chip 
              label={table.columns?.length || 0} 
              size="small" 
              color="primary" 
              variant="outlined"
            />
          </TableCell>
          <TableCell align="center">
            <Chip 
              label={table.foreign_keys?.length || 0} 
              size="small" 
              color="secondary" 
              variant="outlined"
            />
          </TableCell>
          <TableCell align="center">
            <Chip 
              label={table.indexes?.length || 0} 
              size="small" 
              color="success" 
              variant="outlined"
            />
          </TableCell>
        </TableRow>
        <TableRow>
          <TableCell style={{ paddingBottom: 0, paddingTop: 0 }} colSpan={4}>
            <Collapse in={isExpanded} timeout="auto" unmountOnExit>
              <Box sx={{ margin: 2 }}>
                <Typography variant="h6" gutterBottom component="div">
                  Table Details: {tableName}
                </Typography>
                
                {/* Columns */}
                <Box sx={{ mb: 3 }}>
                  <Typography variant="subtitle1" gutterBottom>
                    <TableChartIcon sx={{ verticalAlign: 'middle', mr: 1 }} />
                    Columns ({table.columns?.length || 0})
                  </Typography>
                  <TableContainer component={Paper} variant="outlined">
                    <Table size="small">
                      <TableHead>
                        <TableRow>
                          <TableCell>Column Name</TableCell>
                          <TableCell>Data Type</TableCell>
                          <TableCell align="center">Nullable</TableCell>
                          <TableCell align="center">Primary Key</TableCell>
                          <TableCell>Default Value</TableCell>
                        </TableRow>
                      </TableHead>
                      <TableBody>
                        {table.columns?.map((column, idx) => (
                          <TableRow key={idx}>
                            <TableCell>
                              <Box display="flex" alignItems="center" gap={1}>
                                {column.primary_key && <VpnKeyIcon color="warning" fontSize="small" />}
                                <Typography variant="body2" fontWeight={column.primary_key ? "bold" : "normal"}>
                                  {column.name}
                                </Typography>
                              </Box>
                            </TableCell>
                            <TableCell>
                              <Chip 
                                label={column.type} 
                                size="small" 
                                color={getColumnTypeColor(column.type)}
                                variant="outlined"
                              />
                            </TableCell>
                            <TableCell align="center">
                              <Chip 
                                label={column.nullable ? 'Yes' : 'No'} 
                                size="small" 
                                color={column.nullable ? 'default' : 'error'}
                                variant="outlined"
                              />
                            </TableCell>
                            <TableCell align="center">
                              {column.primary_key && (
                                <Chip 
                                  label="PK" 
                                  size="small" 
                                  color="warning"
                                />
                              )}
                            </TableCell>
                            <TableCell>
                              <Typography variant="body2" color="textSecondary">
                                {column.default || '-'}
                              </Typography>
                            </TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  </TableContainer>
                </Box>

                {/* Foreign Keys */}
                {table.foreign_keys && table.foreign_keys.length > 0 && (
                  <Box sx={{ mb: 3 }}>
                    <Typography variant="subtitle1" gutterBottom>
                      <LinkIcon sx={{ verticalAlign: 'middle', mr: 1 }} />
                      Foreign Keys ({table.foreign_keys.length})
                    </Typography>
                    <TableContainer component={Paper} variant="outlined">
                      <Table size="small">
                        <TableHead>
                          <TableRow>
                            <TableCell>Column</TableCell>
                            <TableCell>References Table</TableCell>
                            <TableCell>References Column</TableCell>
                          </TableRow>
                        </TableHead>
                        <TableBody>
                          {table.foreign_keys.map((fk, idx) => (
                            <TableRow key={idx}>
                              <TableCell>
                                <Typography variant="body2" fontWeight="medium">
                                  {fk.column}
                                </Typography>
                              </TableCell>
                              <TableCell>
                                <Chip 
                                  label={fk.referenced_table} 
                                  size="small" 
                                  color="primary"
                                  variant="outlined"
                                />
                              </TableCell>
                              <TableCell>
                                <Typography variant="body2">
                                  {fk.referenced_column}
                                </Typography>
                              </TableCell>
                            </TableRow>
                          ))}
                        </TableBody>
                      </Table>
                    </TableContainer>
                  </Box>
                )}

                {/* Indexes */}
                {table.indexes && table.indexes.length > 0 && (
                  <Box sx={{ mb: 2 }}>
                    <Typography variant="subtitle1" gutterBottom>
                      <SpeedIcon sx={{ verticalAlign: 'middle', mr: 1 }} />
                      Indexes ({table.indexes.length})
                    </Typography>
                    <TableContainer component={Paper} variant="outlined">
                      <Table size="small">
                        <TableHead>
                          <TableRow>
                            <TableCell>Index Name</TableCell>
                            <TableCell>Columns</TableCell>
                            <TableCell align="center">Unique</TableCell>
                          </TableRow>
                        </TableHead>
                        <TableBody>
                          {table.indexes.map((index, idx) => (
                            <TableRow key={idx}>
                              <TableCell>
                                <Typography variant="body2" fontWeight="medium">
                                  {index.name}
                                </Typography>
                              </TableCell>
                              <TableCell>
                                <Box display="flex" gap={0.5} flexWrap="wrap">
                                  {index.columns?.map((col, colIdx) => (
                                    <Chip 
                                      key={colIdx}
                                      label={col} 
                                      size="small" 
                                      variant="outlined"
                                    />
                                  ))}
                                </Box>
                              </TableCell>
                              <TableCell align="center">
                                <Chip 
                                  label={index.unique ? 'Yes' : 'No'} 
                                  size="small" 
                                  color={index.unique ? 'success' : 'default'}
                                  variant="outlined"
                                />
                              </TableCell>
                            </TableRow>
                          ))}
                        </TableBody>
                      </Table>
                    </TableContainer>
                  </Box>
                )}
              </Box>
            </Collapse>
          </TableCell>
        </TableRow>
      </>
    );
  };

  const tableNames = Object.keys(schema.tables);
  const totalTables = tableNames.length;
  const totalColumns = Object.values(schema.tables).reduce((sum, table) => sum + (table.columns?.length || 0), 0);
  const totalForeignKeys = Object.values(schema.tables).reduce((sum, table) => sum + (table.foreign_keys?.length || 0), 0);

  return (
    <Paper elevation={3} sx={{ p: 3 }}>
      <Box display="flex" alignItems="center" gap={2} mb={3}>
        <StorageIcon color="primary" />
        <Typography variant="h5">Database Schema</Typography>
        <Chip 
          label={`${schema.database_type?.toUpperCase()}`} 
          color="primary" 
          variant="outlined"
        />
      </Box>

      {/* Schema Statistics */}
      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={4}>
          <Card variant="outlined">
            <CardContent sx={{ textAlign: 'center', py: 2 }}>
              <Typography variant="h4" color="primary">
                {totalTables}
              </Typography>
              <Typography variant="body2" color="textSecondary">
                Tables
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={4}>
          <Card variant="outlined">
            <CardContent sx={{ textAlign: 'center', py: 2 }}>
              <Typography variant="h4" color="secondary">
                {totalColumns}
              </Typography>
              <Typography variant="body2" color="textSecondary">
                Total Columns
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={4}>
          <Card variant="outlined">
            <CardContent sx={{ textAlign: 'center', py: 2 }}>
              <Typography variant="h4" color="success.main">
                {totalForeignKeys}
              </Typography>
              <Typography variant="body2" color="textSecondary">
                Foreign Keys
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Tables Overview */}
      <TableContainer component={Paper} variant="outlined">
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>
                <Typography variant="subtitle1" fontWeight="medium">
                  Table Name
                </Typography>
              </TableCell>
              <TableCell align="center">
                <Typography variant="subtitle1" fontWeight="medium">
                  Columns
                </Typography>
              </TableCell>
              <TableCell align="center">
                <Typography variant="subtitle1" fontWeight="medium">
                  Foreign Keys
                </Typography>
              </TableCell>
              <TableCell align="center">
                <Typography variant="subtitle1" fontWeight="medium">
                  Indexes
                </Typography>
              </TableCell>            </TableRow>
          </TableHead>
          <TableBody>
            {Object.entries(schema.tables).map(([tableName, table]) => (
              <TableRowComponent key={tableName} table={table} tableName={tableName} />
            ))}
          </TableBody>
        </Table>
      </TableContainer>
    </Paper>
  );
};

export default SchemaViewer;
