# Electronic Invoice Integration - Configuration Guide

## Initial Setup

### 1. System Requirements

Before installing the Electronic Invoice Integration app, ensure your system meets the following requirements:

- **ERPNext Version**: 14.0 or higher
- **Frappe Framework**: 14.0 or higher
- **Python Version**: 3.7 or higher
- **Database**: MariaDB 10.3+ or MySQL 8.0+
- **Memory**: Minimum 4GB RAM recommended
- **Storage**: Additional 2GB for temporary files and logs

### 2. Permissions and Roles

Create or assign the following roles for proper access control:

#### System Manager
- Full access to all electronic invoice features
- Configuration management
- User access control

#### Purchase Manager
- Configure electronic invoice endpoints
- Process and review electronic invoices
- Access to dashboard and reports

#### Purchase User
- View and process assigned electronic invoices
- Create suppliers and items
- Limited configuration access

#### Accounts User
- View electronic invoice reports
- Access processed purchase invoices
- Limited processing permissions

## Endpoint Configuration

### PEPPOL BIS 3.0 Configuration

For PEPPOL BIS 3.0 compliance, configure the following:

```json
{
  "standard_type": "PEPPOL BIS 3.0",
  "api_version": "v3",
  "field_mappings": [
    {
      "source_field": "cbc:ID",
      "target_field": "Invoice Number",
      "data_type": "String",
      "required_field": true
    },
    {
      "source_field": "cbc:IssueDate",
      "target_field": "Invoice Date",
      "data_type": "Date",
      "required_field": true
    },
    {
      "source_field": "cbc:TaxAmount",
      "target_field": "Total Amount",
      "data_type": "Currency",
      "required_field": true
    }
  ]
}
```

### UBL 2.1 Configuration

For UBL 2.1 compatibility:

```json
{
  "standard_type": "UBL 2.1",
  "api_version": "v2.1",
  "field_mappings": [
    {
      "source_field": "ID",
      "target_field": "Invoice Number",
      "data_type": "String",
      "required_field": true
    },
    {
      "source_field": "IssueDate",
      "target_field": "Invoice Date",
      "data_type": "Date",
      "required_field": true
    }
  ]
}
```

### XRechnung (Germany) Configuration

For German XRechnung compliance:

```json
{
  "standard_type": "XRechnung (Germany)",
  "api_version": "v2.1",
  "additional_validation": true,
  "required_fields": [
    "cbc:CustomizationID",
    "cbc:ProfileID",
    "cbc:ProfileExecutionID"
  ]
}
```

## Authentication Setup

### API Key Authentication

For simple API key authentication:

```
Authentication Type: API Key
Headers:
  Authorization: Bearer YOUR_API_KEY_HERE
  Content-Type: application/json
```

### OAuth 2.0 Configuration

For OAuth 2.0 authentication:

```
Authentication Type: OAuth 2.0
OAuth Details:
  Client ID: YOUR_CLIENT_ID
  Client Secret: YOUR_CLIENT_SECRET
  Token URL: https://auth.example.com/oauth/token
  Scope: read:invoices write:invoices
  Grant Type: Client Credentials
```

### Certificate Authentication

For certificate-based authentication:

```
Authentication Type: Certificate
Certificate Details:
  Certificate File: path/to/cert.pem
  Private Key File: path/to/key.pem
  CA Certificate: path/to/ca.pem
  Passphrase: [optional]
```

## Field Mapping Configuration

### Common Field Mappings

| Source Field | Target Field | Data Type | Required | Default Value |
|--------------|--------------|-----------|----------|---------------|
| cbc:ID | Invoice Number | String | Yes | - |
| cbc:IssueDate | Invoice Date | Date | Yes | - |
| cac:AccountingSupplierParty/cac:Party/cac:PartyName/cbc:Name | Vendor Name | String | Yes | - |
| cbc:TaxAmount | Total Amount | Currency | Yes | 0.00 |
| cbc:DocumentCurrencyCode | Currency | String | No | USD |
| cac:Item/cbc:Description | Item Description | String | Yes | - |
| cbc:InvoicedQuantity | Quantity | Float | Yes | 0.000 |
| cbc:PriceAmount | Unit Price | Currency | Yes | 0.00 |

### Custom Field Transformations

You can apply custom transformations to field values using Python expressions:

```python
# Example: Convert date format
transformation_rule: "datetime.strptime(value, '%Y-%m-%d').strftime('%d/%m/%Y')"

# Example: Calculate tax amount
transformation_rule: "float(net_amount) * 0.20 if float(net_amount) > 100 else 0"

# Example: Format currency
transformation_rule: "'{:.2f}'.format(float(value))"
```

### Validation Rules

Apply validation rules to ensure data quality:

```python
# Example: Validate email format
validation_rule: "import re; bool(re.match(r'^[\\w\\.-]+@[\\w\\.-]+\\.[a-zA-Z]+$', value))"

# Example: Validate date range
validation_rule: "from datetime import datetime, date; date.fromisoformat(value) <= datetime.now().date()"

# Example: Validate positive amounts
validation_rule: "float(value) >= 0"
```

## Processing Configuration

### Auto-Processing Settings

Configure automatic processing based on confidence levels:

```json
{
  "auto_process": true,
  "auto_approve_threshold": 90,
  "auto_create_items_threshold": 70,
  "require_approval_threshold": 80
}
```

### Default Values

Set default values for new records:

```json
{
  "default_price_list": "Standard Buying",
  "default_warehouse": "Finished Goods",
  "default_item_group": "All Item Groups",
  "default_uom": "Nos"
}
```

### Matching Thresholds

Configure matching confidence thresholds:

```json
{
  "vendor_match_threshold": 80,
  "item_match_threshold": 70,
  "price_match_tolerance": 5.0,
  "fuzzy_match_threshold": 75
}
```

## Security Configuration

### Data Encryption

Enable encryption for sensitive data:

```json
{
  "encrypt_auth_credentials": true,
  "encrypt_invoice_data": true,
  "encryption_algorithm": "AES-256"
}
```

### Access Control

Configure role-based access:

```json
{
  "allowed_roles": [
    "System Manager",
    "Purchase Manager",
    "Purchase User",
    "Accounts User"
  ],
  "restricted_fields": [
    "auth_credentials",
    "raw_invoice_data"
  ]
}
```

### Audit Logging

Enable comprehensive audit logging:

```json
{
  "enable_audit_log": true,
  "log_level": "INFO",
  "log_file_path": "/var/log/electronic-invoice-integration.log",
  "log_rotation": "daily",
  "log_retention_days": 90
}
```

## Integration Setup

### API Integration

Configure REST API endpoints:

```json
{
  "base_url": "https://api.example.com",
  "timeout": 30,
  "retry_attempts": 3,
  "rate_limit": 100,
  "webhook_url": "https://your-erpnext.com/api/webhook"
}
```

### Email Integration

Configure email-based invoice processing:

```json
{
  "email_processing": true,
  "imap_server": "imap.example.com",
  "imap_port": 993,
  "email_filter": "FROM:invoice@supplier.com SUBJECT:Invoice",
  "attachment_types": ["pdf", "xml", "ubl"]
}
```

### File Watch Integration

Configure folder monitoring:

```json
{
  "watch_folder": "/var/electronic-invoices/incoming",
  "processed_folder": "/var/electronic-invoices/processed",
  "file_types": ["xml", "json", "edi", "ubl"],
  "auto_process": true
}
```

## Performance Optimization

### Database Optimization

Configure database settings for optimal performance:

```sql
-- Add indexes for frequently queried fields
CREATE INDEX idx_electronic_invoice_status ON `tabElectronic Invoice` (status);
CREATE INDEX idx_electronic_invoice_vendor ON `tabElectronic Invoice` (matched_supplier);
CREATE INDEX idx_electronic_invoice_date ON `tabElectronic Invoice` (posting_date);

-- Optimize field mappings table
CREATE INDEX idx_field_mapping_source ON `tabElectronic Invoice Field Mapping` (source_field);
CREATE INDEX idx_field_mapping_target ON `tabElectronic Invoice Field Mapping` (target_field);
```

### Caching Configuration

Enable caching for improved performance:

```json
{
  "enable_caching": true,
  "cache_timeout": 3600,
  "cache_supplier_data": true,
  "cache_item_data": true,
  "cache_vendor_items": true
}
```

### Background Processing

Configure background tasks:

```json
{
  "background_processing": true,
  "max_concurrent_jobs": 5,
  "job_timeout": 3600,
  "retry_failed_jobs": true,
  "max_retries": 3
}
```

## Monitoring and Alerts

### Health Checks

Configure health check endpoints:

```json
{
  "health_check_endpoint": "/api/health",
  "check_database_connection": true,
  "check_endpoint_connectivity": true,
  "check_disk_space": true
}
```

### Alert Configuration

Set up monitoring alerts:

```json
{
  "alerts": {
    "failed_invoice_processing": {
      "threshold": 5,
      "time_window": 3600,
      "notification_methods": ["email", "webhook"]
    },
    "endpoint_connection_issues": {
      "threshold": 3,
      "time_window": 900,
      "notification_methods": ["email"]
    },
    "disk_space_warning": {
      "threshold": 85,
      "notification_methods": ["email", "slack"]
    }
  }
}
```

## Backup and Recovery

### Data Backup

Configure automated backups:

```json
{
  "backup_enabled": true,
  "backup_frequency": "daily",
  "backup_retention": 30,
  "backup_location": "/backup/electronic-invoice-integration/",
  "backup_compression": true,
  "backup_encryption": true
}
```

### Disaster Recovery

Configure disaster recovery procedures:

```json
{
  "disaster_recovery": {
    "rto": 3600,
    "rpo": 300,
    "backup_validation": true,
    "auto_failover": false,
    "recovery_procedures": "/docs/recovery-procedures.md"
  }
}
```

## Troubleshooting

### Common Configuration Issues

1. **Endpoint Authentication Failures**
   - Verify authentication credentials
   - Check network connectivity
   - Review SSL certificate validity

2. **Field Mapping Errors**
   - Validate source field names
   - Check data type consistency
   - Review transformation rules

3. **Performance Issues**
   - Monitor database performance
   - Check background job status
   - Review cache hit rates

### Log Analysis

Common log patterns to monitor:

```
ERROR: Endpoint connection failed
WARNING: Field mapping validation error
INFO: Successfully processed invoice
DEBUG: Matching confidence: 85%
```

### Debug Mode

Enable debug mode for troubleshooting:

```json
{
  "debug_mode": true,
  "log_sql_queries": true,
  "log_api_requests": true,
  "log_matching_details": true
}
```

## Support and Maintenance

### Regular Maintenance Tasks

1. **Daily**: Review processing logs and error reports
2. **Weekly**: Update field mappings and endpoint configurations
3. **Monthly**: Performance analysis and optimization review
4. **Quarterly**: Security audit and dependency updates

### Support Contacts

- **Technical Support**: support@minimax.com
- **Emergency Contact**: +1-XXX-XXX-XXXX
- **Documentation**: https://docs.minimax.com/electronic-invoice-integration
- **Community Forum**: https://community.minimax.com

---

This configuration guide provides comprehensive setup instructions for the Electronic Invoice Integration application. For additional support, please contact our technical team.