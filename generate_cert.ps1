# Certificate Generation Script for Windows (PowerShell)
# This script generates a self-signed certificate and private key for the server.

$certSubject = "CN=localhost"
$certPath = "server.crt"
$keyPath = "server.key"

# Generate a self-signed certificate and export it as a PFX
$cert = New-SelfSignedCertificate -DnsName "localhost" -CertStoreLocation "cert:\CurrentUser\My" -NotAfter (Get-Date).AddYears(1)
$pwd = ConvertTo-SecureString -String "password" -Force -AsPlainText
Export-PfxCertificate -Cert $cert -FilePath "temp.pfx" -Password $pwd

# Export the certificate to PEM format
openssl pkcs12 -in temp.pfx -clcerts -nokeys -out $certPath -password pass:password
# Export the private key to PEM format
openssl pkcs12 -in temp.pfx -nocerts -nodes -out $keyPath -password pass:password

# Clean up
Remove-Item temp.pfx

Write-Host "Certificate and key generated: $certPath, $keyPath"
