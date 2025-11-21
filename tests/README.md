# Test Suite

Organized test files for the POS Simulator application.

## Structure

### `/api` - API & Authentication Tests

- `test_api_protection.py` - API endpoint permission tests
- `test_admin_profile_protection.py` - Admin profile security tests
- `test_routes.ps1` - Route validation tests
- `test_api_response.json` - Sample API response data
- `test_request.json` - Sample request payloads
- `test_payload.json` - Test payload data
- `test_register_api.html` - Registration API test UI

### `/unit` - Unit Tests

- `test_parser.py` - Parser logic tests
- `test_transaction_parser.py` - Transaction parsing tests
- `test_transaction_types.py` - Transaction type validation
- `test_banking_transaction_format.py` - Banking format tests
- `test_format_bytes.py` - Byte formatting tests
- `test_v1_format.py` - V1 format compatibility tests
- `test_paths.py` - Path handling tests
- `test_errors.py` - Error handling tests
- `test_real_file.py` - File operation tests
- `test_banking_config.json` - Banking test configuration
- `test_conversion_sample.json` - Conversion test data
- `test_conversion_sample.metadata.json` - Metadata test data

### `/integration` - Integration Tests

- `test_verticals.py` - Vertical integration tests
- `test_video_analysis.py` - Video analysis pipeline tests
- `test_video_sync.py` - Video synchronization tests
- `test_analytics_install.py` - Analytics installation tests
- `test_workflow.py` - Complete workflow tests
- `test_terminal_sync.py` - Terminal sync tests
- `test_terminal_save.py` - Terminal save tests
- `test_void_generation.py` - Void transaction tests
- `test-transaction-mode.html` - Transaction mode testing UI

### `/debug` - Debug & Analysis Tests

- `test_debug_stats.py` - Debug statistics tests
- `test_enhanced_detection.py` - Enhanced detection tests
- `test_metadata_detection.py` - Metadata detection tests
- `test_broad_zones.py` - Zone detection tests
- `test_improved_analysis.py` - Analysis improvement tests
- `test_save.ps1` - Save operation tests
- `TEST_ANALYTICS_UI.html` - Analytics UI testing

## Running Tests

### Python Tests

```bash
# Run all tests
python -m pytest tests/

# Run specific test category
python -m pytest tests/unit/
python -m pytest tests/integration/
python -m pytest tests/api/

# Run specific test file
python -m pytest tests/unit/test_parser.py
```

### PowerShell Tests

```powershell
# Run PowerShell test scripts
.\tests\api\test_routes.ps1
.\tests\debug\test_save.ps1
```

## Test Coverage

To generate coverage reports:

```bash
python -m pytest tests/ --cov=app --cov-report=html
```

## Adding New Tests

1. Place test files in the appropriate category directory
2. Follow naming convention: `test_*.py` or `test_*.ps1`
3. Include docstrings describing test purpose
4. Add test data files (JSON/HTML) in the same directory
