# Code Signing Guide for POS-Trigger-Monitor

## Why Code Signing?

- Eliminates most antivirus false positives
- Establishes trust and authenticity
- Required for enterprise deployment
- Prevents tampering warnings

## Code Signing Certificate Options

### 1. Standard Code Signing Certificate (~$300/year)

**Providers:**

- DigiCert: https://www.digicert.com/code-signing/
- GlobalSign: https://www.globalsign.com/code-signing-certificate
- Sectigo: https://sectigo.com/ssl-certificates-tls/code-signing

**Requirements:**

- Business verification
- Valid for 1-3 years
- Supports standard executables

### 2. Extended Validation (EV) Code Signing (~$500/year)

**Benefits:**

- Immediate SmartScreen reputation
- Hardware security module (HSM) required
- Higher trust level
- No "Unknown Publisher" warnings

**Providers:**

- Same as above, EV tier

## Signing Process

### 1. Obtain Certificate

```bash
# After purchasing, you'll receive:
- Certificate file (.p12 or .pfx)
- Private key password
- Intermediate certificates
```

### 2. Install Certificate

```cmd
# Import to Windows Certificate Store
certlm.msc
# Or use PowerShell
Import-PfxCertificate -FilePath "cert.pfx" -CertStoreLocation "Cert:\CurrentUser\My"
```

### 3. Sign the Executable

```cmd
# Using Windows SDK signtool
signtool sign /f "certificate.pfx" /p "password" /t http://timestamp.digicert.com "POS-Trigger-Monitor.exe"

# Or with SHA256 timestamping (recommended)
signtool sign /f "certificate.pfx" /p "password" /tr http://timestamp.digicert.com /td sha256 /fd sha256 "POS-Trigger-Monitor.exe"
```

### 4. Verify Signature

```cmd
signtool verify /pa "POS-Trigger-Monitor.exe"
```

## Automated Signing in Build Process

### Update build_exe.bat:

```batch
@echo off
echo Building executable...
pyinstaller --noconfirm --clean pos_app.spec

echo Signing executable...
if exist "dist\POS-Trigger-Monitor.exe" (
    signtool sign /f "%CODE_SIGN_CERT%" /p "%CODE_SIGN_PASS%" /tr http://timestamp.digicert.com /td sha256 /fd sha256 "dist\POS-Trigger-Monitor.exe"
    if %errorlevel% equ 0 (
        echo Signing successful
    ) else (
        echo Signing failed
    )
) else (
    echo Executable not found for signing
)
```

### Environment Variables:

```cmd
set CODE_SIGN_CERT=path\to\certificate.pfx
set CODE_SIGN_PASS=certificate_password
```

## SmartScreen Reputation

**New certificates** may still trigger SmartScreen warnings until reputation is built:

1. **Submit to Microsoft:**

   - https://www.microsoft.com/wdsi/filesubmission
   - Include application details and purpose

2. **Build Reputation:**

   - Multiple downloads from different users
   - No malware reports
   - Regular updates with same certificate

3. **Enterprise Deployment:**
   - Use Group Policy to trust your certificate
   - Deploy via System Center Configuration Manager
   - Add to enterprise certificate store

## Certificate Management

### Security Best Practices:

- Store certificate on hardware security module (HSM)
- Use strong passwords
- Limit access to signing infrastructure
- Monitor certificate usage
- Set up certificate renewal alerts

### Backup Strategy:

- Secure backup of certificate files
- Document renewal procedures
- Test signing process regularly

## Cost-Benefit Analysis

**Investment:** $300-500/year + setup time
**Benefits:**

- Eliminates 90%+ of antivirus issues
- Professional appearance
- Enterprise deployment readiness
- Customer trust and confidence

**For production deployment, code signing is strongly recommended.**
